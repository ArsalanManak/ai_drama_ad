"""Build bounded advisory context. Required production rules remain in AGENTS.md."""
import json

from . import retrieval
from .plan import require, string


def pack(pg, project, model, query, clip=None, budget=3200, vectors=False):
    require(512 <= budget <= 12000, "Use a context budget of 512–12000 characters")
    require(len(string(query, "query")) <= 500, "Use a query up to 500 characters")
    edges = pg.graph(project, clip) if clip else []
    hits = retrieval.search(pg, project, model, query, vectors=vectors, limit=10)
    # Keep explicit routes first. Favor reviewed material over raw experience.
    priority = {"preference": 0, "lesson": 1, "guide": 2, "experience": 3}
    hits.sort(key=lambda row: priority[row["kind"]])
    explicit = bool(hits and hits[0].get("match") == "explicit")
    result = {"required": "Read AGENTS.md and the relevant full route. Resolve conflicts with the producer.",
              "edges": [], "sources": [], "omitted": len(edges) + len(hits)}

    def fits():
        return len(json.dumps(result, ensure_ascii=False)) <= budget

    groups = [("edges", edges), ("sources", hits)]
    for key, rows in reversed(groups) if explicit else groups:
        for row in rows:
            result[key].append(row)
            result["omitted"] -= 1
            if key == "sources" and explicit and not fits():
                while row["body"] and not fits():
                    excess = len(json.dumps(result, ensure_ascii=False)) - budget
                    row["body"] = row["body"][:-max(excess, 1)]
            if not fits():
                result[key].pop()
                result["omitted"] += 1
    return result
