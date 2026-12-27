"""Local hybrid retrieval and an explicit, opt-in Supabase REST adapter."""
from collections import defaultdict
import json
from math import sqrt
from pathlib import Path
import os
import re
import sqlite3
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .learning import active, digest, scoped
from .plan import require, string
from .routing import index, topic

ENCODER = "BAAI/bge-small-en-v1.5"


def documents(path, project, model):
    for key in index():
        body = topic(key)
        yield {"id": key, "kind": "guide", "body": body, "version": digest(body)}
    if not isinstance(path, Path):
        yield from path.preferences(project, model)
    for event in active(path, project, model):
        yield {"id": event["version"], "kind": "lesson", "version": event["version"],
               "body": (f"{event['route']} | {event.get('resolution', event['reason'])} | "
                        f"{event['problem']} | {event['attempt']}")}
    for row in scoped(path, project, model):
        yield {"id": row["id"], "kind": "experience", "version": digest(row),
               "body": (f"Evidence only. Result {row['result']}, producer {row['human']}. "
                        f"{row['problem']} | {row['observation']} | {row['attempt']}")}


def encoder():
    try:
        from fastembed import TextEmbedding
    except ImportError as exc:
        raise ValueError("Install the optional requirements-search.txt to enable vectors") from exc
    return TextEmbedding(ENCODER, threads=2, cache_dir=os.getenv("DRAMA_MODEL_CACHE"))


def embed(docs, engine):
    vectors = engine.passage_embed([r["body"] for r in docs])
    for row, vector in zip(docs, vectors, strict=True):
        row["embedding"] = vector.tolist()
        row["encoder"] = ENCODER
    return docs


def cosine(a, b):
    dot = sum(x*y for x, y in zip(a, b, strict=True))
    norm = sqrt(sum(x*x for x in a) * sum(y*y for y in b))
    return dot / norm if norm else 0.0


def local_search(docs, text, vector=None, limit=5):
    tokens = re.findall(r"\w+", text, flags=re.UNICODE)
    require(tokens, "Enter a search phrase")
    con = sqlite3.connect(":memory:")
    try:
        con.execute("create virtual table corpus using fts5(body, tokenize='porter unicode61')")
        con.executemany("insert into corpus(rowid,body) values (?,?)",
                        ((i, d["body"]) for i, d in enumerate(docs)))
        query = " OR ".join('"' + t + '"' for t in tokens[:64])
        lexical = [r[0] for r in con.execute(
            "select rowid from corpus where corpus match ? order by rank,rowid limit 40", (query,))]
    finally:
        con.close()
    semantic = []
    if vector is not None:
        eligible = [i for i, row in enumerate(docs) if row.get("encoder") == ENCODER]
        semantic = sorted(eligible, key=lambda i: -cosine(vector, docs[i]["embedding"]))[:40]
    scores = defaultdict(float)
    for ranking in (lexical, semantic):
        for rank, idx in enumerate(ranking, 1):
            scores[idx] += 1/(60+rank)
    result = []
    for idx in sorted(scores, key=lambda i: (-scores[i], docs[i]["id"]))[:limit]:
        row = {k: docs[idx][k] for k in ("id", "kind", "version", "body")}
        result.append(dict(row, score=scores[idx]))
    return result


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def rpc(method, payload):
    url = string(os.getenv("SUPABASE_URL"), "SUPABASE_URL").rstrip("/")
    require(re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co", url), "Expected Supabase project URL")
    key = string(os.getenv("SUPABASE_PUBLISHABLE_KEY"), "SUPABASE_PUBLISHABLE_KEY")
    require(key.startswith("sb_publishable_"), "Use a publishable key")
    token = string(os.getenv("SUPABASE_ACCESS_TOKEN"), "signed-in user access token")
    request = Request(url + "/rest/v1/rpc/drama_" + method,
                      data=json.dumps(payload, allow_nan=False).encode(),
                      headers={"Content-Type": "application/json", "apikey": key,
                               "Authorization": "Bearer " + token})
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise ValueError(f"Supabase {method} failed (HTTP {exc.code})") from None
    except URLError:
        raise ValueError("Could not connect to Supabase") from None


def search(path, project, model, text, vectors=False, cloud=False, limit=5):
    require(1 <= limit <= 10, "Use a result limit between 1 and 10")
    string(text, "query")
    if text in set(index()):
        body = topic(text)
        return [{"kind": "guide", "id": text, "body": body, "version": digest(body), "match": "explicit"}]
    engine = encoder() if vectors else None
    query = next(iter(engine.query_embed(text))).tolist() if engine else None
    if cloud:
        rows = rpc("search", dict(p_project=project, p_model=model, p_query=text,
                                  p_vector=query, p_encoder=ENCODER if engine else None, p_limit=limit))
        # A stale remote copy must never reinstate a revoked or superseded lesson.
        current = {e["version"] for e in active(path, project, model)}
        rows = [r for r in rows if r["kind"] != "lesson" or r["version"] in current]
    elif not isinstance(path, Path):
        rows = path.search(project, model, text, engine, query, limit)
    else:
        docs = list(documents(path, project, model))
        rows = local_search(embed(docs, engine) if engine else docs, text, query, limit)
    for row in rows:
        row["body"] = row["body"][:600]
    return rows
