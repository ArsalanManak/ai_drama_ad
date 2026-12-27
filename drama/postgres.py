"""Transaction-scoped storage for a trusted local operator."""
from dataclasses import dataclass
import json
import sqlite3
from contextlib import closing

from psycopg.types.json import Jsonb

from . import checkpoint, learning, memory, retrieval
from .plan import plan, require, string
from .routing import ROOT, index, topic


@dataclass(frozen=True)
class Postgres:
    db: object
    owner: str
    kind: str = "experience"

    def stream(self, kind):
        return Postgres(self.db, self.owner, kind)

    def append(self, row):
        self.db.execute("insert into drama.events(owner,kind,data) values (%s,%s,%s)",
                        (self.owner, self.kind, Jsonb(row)))

    def history(self, project=None, model=None, problem=None, identifier=None, recent=False):
        sql = "select data from drama.events where owner=%s and kind=%s"
        params = [self.owner, self.kind]
        if project is not None:
            sql += " and (data->>'project'=%s"
            if self.kind in ("experience", "preference"):
                sql += " or data->>'scope'='personal'"
            sql += ")"
            params.append(project)
        for field, value in (("model", model), ("problem", problem), ("id", identifier)):
            if value is not None:
                sql += f" and data->>'{field}'=%s"
                params.append(value)
        sql += " order by seq desc limit 5" if recent else " order by seq"
        for row in self.db.execute(sql, params):
            yield row["data"]

    def restore(self, project, revision=None, optional=False):
        sql = "select revision,payload from drama.runs where owner=%s and project=%s"
        args = [self.owner, project]
        if revision is not None:
            sql += " and revision=%s"
            args.append(revision)
        row = self.db.execute(sql + " order by revision desc limit 1", args).fetchone()
        require(optional or row, "Unknown revision")
        return row

    def save(self, project, payload, revision):
        string(project, "project ID")
        last = self.restore(project, optional=True)
        require(revision == (last["revision"] + 1 if last else 1), "Stale checkpoint revision")
        if last:
            checkpoint.transition(last["payload"], payload)
        self.db.execute("insert into drama.runs(owner,project,revision,payload) values (%s,%s,%s,%s)",
                        (self.owner, project, revision, Jsonb(payload)))
        state = payload["state"]
        clips = plan(payload["project"], state)["clips"]
        for key, clip in clips.items():
            for source, asset in set(clip["needs"]):
                take = state.get(key, {}).get("borrowed", {}).get(source)
                self.db.execute("insert into drama.edges values (%s,%s,%s,%s,%s,%s,%s)",
                                (self.owner, project, revision, key, source, asset, take))
        return {"revision": revision, "script_version": payload["script_version"]}

    def graph(self, project, clip):
        return self.db.execute("""select clip,source,asset,take,revision from drama.edges
            where owner=%s and project=%s and (clip=%s or source=%s)
            and revision=(select max(revision) from drama.runs where owner=%s and project=%s)
            order by clip,source,asset""",
            (self.owner, project, clip, clip, self.owner, project)).fetchall()

    def import_files(self, path):
        """One-way, all-or-nothing import of this profile into an empty local namespace."""
        exists = self.db.execute("""select 1 from drama.events where owner=%s
                                  union all select 1 from drama.runs where owner=%s limit 1""",
                                 (self.owner, self.owner)).fetchone()
        require(not exists, "Import requires an empty PostgreSQL profile")
        counts = {"experiences": 0, "decisions": 0, "revisions": 0}
        for row in memory.history(path):
            memory.record(self, row)
            counts["experiences"] += 1
        for event in memory.history(learning.events(path)):
            self.stream("decision").append(event)
            counts["decisions"] += 1
        file = path.with_name("runs.sqlite")
        if file.is_file():
            with closing(sqlite3.connect(file.as_uri() + "?mode=ro", uri=True)) as db:
                for project, revision, data in db.execute(
                        "select project,revision,payload from checkpoints order by project,revision"):
                    payload = json.loads(data)
                    actual = checkpoint.snapshot(payload["project"], payload["state"],
                                                 managed="production" in payload)
                    require(all(payload[key] == value for key, value in actual.items()),
                            "Invalid saved checkpoint")
                    self.save(project, payload, revision)
                    counts["revisions"] += 1
        return counts

    def refresh(self, project, model, engine=None, force=False):
        scope = (self.owner, string(project, "project"), string(model, "model"))
        latest = self.db.execute("""select max(seq) as n from drama.events where owner=%s
            and data->>'model'=%s and (data->>'project'=%s or data->>'scope'='personal')""",
            (self.owner, model, project)).fetchone()["n"]
        generation = learning.digest([1, latest, {key: topic(key) for key in index()}])
        old = self.db.execute("""select generation,encoder from drama.index_state
            where owner=%s and project=%s and model=%s""", scope).fetchone()
        if (not force and old and old["generation"] == generation
                and (engine is None or old["encoder"] == retrieval.ENCODER)):
            return
        docs = list(retrieval.documents(self, project, model))
        previous = self.db.execute("""select kind,id,version,encoder from drama.documents
            where owner=%s and project=%s and model=%s""", scope)
        existing = {(r["kind"], r["id"]): r for r in previous}
        changed = []
        for doc in docs:
            before = existing.pop((doc["kind"], doc["id"]), None)
            if (force or not before or before["version"] != doc["version"]
                    or (engine is not None and before["encoder"] != retrieval.ENCODER)):
                changed.append(doc)
        if engine is not None and changed:
            retrieval.embed(changed, engine)
        with self.db.cursor() as cur:
            for kind, key in existing:
                cur.execute("""delete from drama.documents where owner=%s and project=%s
                    and model=%s and kind=%s and id=%s""", (*scope, kind, key))
            cur.executemany("""insert into drama.documents
                (owner,project,model,kind,id,version,body,encoder,embedding)
                values (%s,%s,%s,%s,%s,%s,%s,%s,%s::vector)
                on conflict(owner,project,model,kind,id) do update
                set body=excluded.body,version=excluded.version,
                    encoder=excluded.encoder,embedding=excluded.embedding""",
                [(*scope, doc["kind"], doc["id"], doc["version"], doc["body"],
                  doc.get("encoder"), json.dumps(doc["embedding"]) if "embedding" in doc else None)
                 for doc in changed])
        self.db.execute("""insert into drama.index_state values(%s,%s,%s,%s,%s)
            on conflict(owner,project,model) do update set generation=excluded.generation,
            encoder=excluded.encoder""", (*scope, generation, retrieval.ENCODER if engine else None))
        return {"documents": len(docs), "updated": len(changed), "removed": len(existing)}

    def search(self, project, model, text, engine, query, limit):
        self.refresh(project, model, engine)
        params = dict(owner=self.owner, project=project, model=model, query=text, limit=limit,
                      vector=json.dumps(query) if query is not None else None,
                      encoder=retrieval.ENCODER if engine else None)
        return self.db.execute((ROOT / "local/search.sql").read_text(encoding="utf-8"),
                               params).fetchall()

    def set_preference(self, entry):
        for key in ("id", "project", "model", "reviewer", "reason"):
            string(entry[key], key)
        require(entry["decision"] in ("approve", "revoke"), "Expected approve or revoke")
        require(entry.get("scope", "project") in ("project", "personal"), "Invalid preference scope")
        if entry["decision"] == "approve":
            require(len(string(entry["body"], "preference")) <= 500, "Use a concise preference")
        self.stream("preference").append(entry)
        return {"decision": entry["decision"], "version": learning.digest(entry)}

    def preferences(self, project, model):
        latest = {}
        for row in self.stream("preference").history(project, model):
            latest[(row.get("scope", "project"), row["id"])] = row
        for (scope, key), row in latest.items():
            if row["decision"] == "approve":
                yield {"kind": "preference", "id": scope + "/" + key, "body": row["body"],
                       "version": learning.digest(row)}
