"""Single-writer, local evidence journal. Keep one private file per owner."""
import json
from collections import deque
import os
import re
from pathlib import Path

from .plan import number, require, string
from .routing import ROOT


def journal(owner):
    require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", owner), "Invalid owner ID")
    return ROOT / "private" / owner / "experiences.jsonl"


def history(path, **filters):
    if not isinstance(path, Path):
        yield from path.history(**filters)
        return
    if path.is_file():
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                yield json.loads(line)


def record(path, entry):
    for field in ("id", "project", "clip", "model", "problem", "observation", "attempt", "evidence"):
        string(entry[field], field)
    require(entry["scope"] in ("project", "personal"), "Choose project or personal scope")
    require(entry["result"] in ("worked", "failed", "unclear"), "Invalid result")
    require(entry["human"] in ("unknown", "approved", "rejected"), "Invalid human review")
    for field in ("scene", "strategy", "take"):
        if field in entry:
            string(entry[field], field)
    if "evaluation" in entry:
        vote = entry["evaluation"]
        require(type(vote["flagged"]) is bool and vote["human"] in ("defect", "clear", "unknown"),
                "Record a detector flag and independent human verdict")
    if "changes" in entry:
        require(isinstance(entry["changes"], list), "Supply a list of changes")
        for change in entry["changes"]:
            string(change, "change")
    for field in ("credits", "tokens", "elapsed_s", "context_chars"):
        if field in entry:
            require(number(entry[field], field) >= 0, f"Invalid {field}")
    if "retrieval" in entry:
        seen = set()
        require(isinstance(entry["retrieval"], list), "Expected retrieval feedback list")
        for hit in entry["retrieval"]:
            key = (string(hit["id"], "retrieved ID"), string(hit["version"], "source version"))
            require(key not in seen, "Duplicate retrieval feedback")
            seen.add(key)
            require(hit["verdict"] in ("helpful", "irrelevant", "missing", "unknown"),
                    "Invalid retrieval verdict")
    if entry["human"] != "unknown":
        string(entry["feedback"], "actual producer feedback")
    require(all(old["id"] != entry["id"] for old in history(path, identifier=entry["id"])), "Duplicate experience ID")
    append(path, entry)
    return {"recorded": entry["id"], "status": "evidence-only"}


def append(path, entry):
    if not isinstance(path, Path):
        path.append(entry)
        return
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False, allow_nan=False) + "\n")


def recall(path, project, model, problem):
    if not isinstance(path, Path):
        return list(reversed(list(path.history(project, model, problem, recent=True))))
    matches = (e for e in history(path)
               if (e["scope"] == "personal" or e["project"] == project)
               and e["model"] == model and e["problem"] == problem)
    return list(deque(matches, maxlen=5))
