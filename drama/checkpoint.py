"""Versioned local pilot runs. A revision records inputs and the exact approved sources."""
import json
import sqlite3
from contextlib import closing

from .learning import digest
from .plan import number, plan, require, string


def snapshot(project, state, *, managed=False):
    schedule = plan(project, state)
    budget = project.get("credit_budget")
    if budget is not None:
        require(number(budget, "budget") >= 0, "Invalid credit budget")
    spent = 0
    for key, item in state.items():
        for source, asset in schedule["clips"][key]["needs"]:
            if item.get("status", "pending") == "pending":
                continue
            version = item.get("borrowed", {}).get(source)
            require(version == state[source]["take"], f"{key}: stale {asset} from {source}")
        if budget is not None:
            for entry in [item, *item.get("repairs", [])]:
                credits = number(entry["credits"], "credits reserved or used")
                require(credits >= 0, "Invalid credits")
                spent += credits
            if managed:
                spent += number(item.get("reserved", 0), "reserved credits")
    # Keep actual overruns visible. Managed runs enforce the budget before reservation.
    require(managed or budget is None or spent <= budget, "Credit budget exceeded")
    return {"project": project, "state": state, "script_version": digest(project["script"]),
            "credits": spent if budget is not None else None}


def transition(old, payload):
    require(("production" in old) == ("production" in payload),
            "Use production events for a managed run")
    require(old["script_version"] == payload["script_version"],
            "Script changed. Use a new project ID for a new locked version")
    for key, before in old["state"].items():
        after = payload["state"].get(key, {})
        repairs = before.get("repairs", [])
        require(after.get("repairs", [])[:len(repairs)] == repairs,
                f"{key}: cannot discard repair history")
        if before.get("status") == "running":
            void = payload.get("production", {}).get("jobs", {}).get(before["job"], {}).get("phase") == "void"
            require(void or after.get("status") in ("reviewed", "repair") or
                    after.get("job") == before["job"], f"{key}: reconcile active job")


def save(path, project_id, payload, revision):
    """Compare and append inside one write transaction. Each run locks one script version."""
    string(project_id, "project ID")
    require(type(revision) is int and revision > 0, "Expected a positive revision")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("begin immediate")
        db.execute("""create table if not exists checkpoints(
                    project text, revision integer, payload text, primary key(project,revision))""")
        last = db.execute("select revision,payload from checkpoints where project=? "
                          "order by revision desc limit 1", (project_id,)).fetchone()
        require(revision == (last[0]+1 if last else 1), "Stale checkpoint revision")
        if last:
            old = json.loads(last[1])
            transition(old, payload)
        db.execute("insert into checkpoints values(?,?,?)",
                   (project_id, revision, json.dumps(payload, allow_nan=False)))
    return {"revision": revision, "script_version": payload["script_version"]}


def restore(path, project_id, revision=None):
    require(path.is_file(), "Missing checkpoint file")
    with closing(sqlite3.connect(path)) as db:
        row = db.execute("select revision,payload from checkpoints where project=? "
                         "and (? is null or revision=?) order by revision desc limit 1",
                         (project_id, revision, revision)).fetchone()
    require(row, "Unknown revision")
    return {"revision": row[0], "payload": json.loads(row[1])}
