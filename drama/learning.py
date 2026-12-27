"""Evidence summaries and reversible producer decisions. No changes to shared rules."""
from collections import defaultdict
from hashlib import sha256
import json
import os

from .memory import history
from .plan import require, string
from .routing import index


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return sha256(data.encode()).hexdigest()


def scoped(path, project, model):
    for row in history(path):
        if row["model"] == model and (row["project"] == project or row["scope"] == "personal"):
            yield row


def candidates(path, project, model, problem):
    """Each record describes one evaluated attempt. Count independent clips separately."""
    groups = defaultdict(list)
    for row in scoped(path, project, model):
        if row["problem"] == problem:
            groups[row["attempt"]].append(row)
    results = []
    for approach, rows in sorted(groups.items()):
        support = [r for r in rows if r["result"] == "worked" and r["human"] == "approved"]
        contrary = [r for r in rows if r["result"] == "failed" or r["human"] == "rejected"]
        distinct = {(r["project"], r["clip"]) for r in support}
        known_cost = all("credits" in r for r in rows)
        cost = sum(r["credits"] for r in rows) if known_cost else None
        results.append({
            "attempt": approach, "records": len(rows),
            "support": [r["id"] for r in support], "contrary": [r["id"] for r in contrary],
            "unverified": len(rows) - len(support) - len(contrary),
            "independent_clips": len(distinct),
            "credits_per_approved_clip": cost / len(distinct) if distinct and known_cost else None,
            "status": "conflict" if contrary and support else "candidate" if support else "observe",
            "evidence_version": digest(rows)
        })
    return results


def events(path):
    return path.with_name("decisions.jsonl")


def decide(path, decision):
    """Record explicit decisions against the current evidence. Nothing auto-promotes."""
    for field in ("project", "model", "problem", "attempt", "reason", "reviewer", "route"):
        string(decision[field], field)
    require(decision["decision"] in ("approve", "revoke"), "Unknown decision")
    require(decision["route"] in set(index()), "Choose a registered route")
    if decision["decision"] == "approve":
        reports = candidates(path, decision["project"], decision["model"], decision["problem"])
        report = next((r for r in reports if r["attempt"] == decision["attempt"]), None)
        require(report and report["support"], "Human-verified evidence is required")
        require(report["evidence_version"] == decision["evidence_version"], "Stale evidence")
        if report["contrary"]:
            string(decision.get("resolution"), "producer resolution for contradictory evidence")
        string(decision.get("regression"), "regression check result")
    entry = dict(decision)
    entry["version"] = digest(decision)
    path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    fd = os.open(events(path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, allow_nan=False) + "\n")
    return {"decision": entry["decision"], "version": entry["version"]}


def active(path, project, model):
    latest = {}
    for event in history(events(path)):
        if (event["project"], event["model"]) == (project, model):
            latest[(event["problem"], event["attempt"])] = event
    for (problem, approach), event in latest.items():
        if event["decision"] != "approve":
            continue
        # New evidence, including a failure, suspends the decision until re-reviewed.
        reports = candidates(path, project, model, problem)
        if any(r["attempt"] == approach and r["evidence_version"] == event["evidence_version"]
               for r in reports):
            yield event


def metrics(path, project, model):
    rows = [r for r in scoped(path, project, model) if r["project"] == project]
    first = {}
    for row in rows:
        first.setdefault(row["clip"], row)
    approved = {r["clip"] for r in rows if r["human"] == "approved"}
    checked = [r for r in first.values() if r["human"] != "unknown"]

    feedback = defaultdict(lambda: dict(helpful=0, irrelevant=0, missing=0, unknown=0))
    for row in rows:
        for hit in row.get("retrieval", []):
            feedback[hit["id"], hit["version"]][hit["verdict"]] += 1
    routes = []
    for (key, version), counts in sorted(feedback.items()):
        action = "observe"
        if counts["missing"]:
            action = "check coverage"
        elif counts["irrelevant"] > counts["helpful"]:
            action = "review ranking"
        routes.append(dict(id=key, version=version, **counts, recommendation=action))

    def per_approved(field):
        if approved and all(field in r for r in rows):
            return sum(r[field] for r in rows) / len(approved)
        return None
    return {"retrieval": routes, "records": len(rows), "clips": len(first), "approved_clips": len(approved),
            "first_record_reviewed": len(checked),
            "first_record_approval_rate": (sum(r["human"] == "approved" for r in checked)
                                           / len(checked) if checked else None),
            "credits_per_approved_clip": per_approved("credits"),
            "tokens_per_approved_clip": per_approved("tokens"),
            "failures": sum(r["result"] == "failed" for r in rows)}
