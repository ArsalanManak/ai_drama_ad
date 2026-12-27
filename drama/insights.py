"""Transparent recommendations, evaluation and regression replay. No automatic rule writes."""
from collections import Counter, defaultdict
import shutil

from . import learning, retrieval
from .plan import require, string
from .routing import index, topic


def reflect(path, project, model, problem):
    reports = learning.candidates(path, project, model, problem)
    valid = {r["attempt"]: r for r in learning.active(path, project, model) if r["problem"] == problem}
    evidence = [r for r in learning.scoped(path, project, model, problem) if r["problem"] == problem]
    confounded = [r["id"] for r in evidence if len(r.get("changes", [])) > 1]
    for row in reports:
        event = valid.get(row["attempt"])
        row["reviewed_lesson"] = event["version"] if event else None
        if event:
            row["limits"] = event.get("resolution", event["reason"])
    conflicts = [r["attempt"] for r in reports if r["status"] == "conflict" and not r["reviewed_lesson"]]
    avoid = [r["attempt"] for r in reports if r["contrary"] and not r["support"]]
    if conflicts:
        next_step = "Present the conflicting evidence to the producer in a pop-up before applying this fix."
    elif valid:
        next_step = "Check the approved scope and conditions against the current take."
    elif any(r["support"] for r in reports):
        next_step = "Replay the defect and ask for producer review before promotion."
    else:
        next_step = "Use learning/discover. Ask for guidance, isolate one change and log the outcome."
    return {"problem": problem, "next": next_step, "unresolved": conflicts,
            "failed_without_support": avoid, "multiple_changes": confounded,
            "reports": sorted(reports, key=lambda r: (not r["reviewed_lesson"],
                               -r["independent_clips"], len(r["contrary"]),
                               r["credits_per_approved_clip"] if r["credits_per_approved_clip"] is not None
                               else float("inf")))}


def measure(rows):
    """Compare operator-labeled attempts, including failures and missing measurements."""
    by_scene = defaultdict(list)
    defects = Counter()
    votes = Counter()
    for row in rows:
        by_scene[row.get("scene", row["clip"])].append(row)
        if row["result"] == "failed":
            defects[row["problem"]] += 1
        if "evaluation" in row:
            judgment = row["evaluation"]
            if judgment["human"] != "unknown":
                votes[(judgment["flagged"], judgment["human"] == "defect")] += 1
    approved = 0
    first = []
    for scene in by_scene.values():
        clips = defaultdict(list)
        for r in scene:
            clips[r["clip"]].append(r["human"])
        approved += all("approved" in values for values in clips.values())
        if all(v[0] != "unknown" for v in clips.values()):
            first.append(all(v[0] == "approved" for v in clips.values()))
    result = {"recorded_scenes": len(by_scene), "approved_scenes": approved,
              "first_reviews": len(first), "first_pass_rate": sum(first)/len(first) if first else None,
              "repeat_failures": {k: v for k, v in defects.items() if v > 1},
              "checked_evaluations": sum(votes.values()), "false_alarms": votes[True, False],
              "misses": votes[False, True], "agreement": (
                  (votes[True, True]+votes[False, False])/sum(votes.values()) if votes else None)}
    for key in ("credits", "tokens", "context_chars", "elapsed_s"):
        result[key+"_per_approved_scene"] = (sum(r[key] for r in rows)/approved
            if approved and all(key in r for r in rows) else None)
    return result


def benchmark(path, project, model):
    groups = defaultdict(list)
    for r in learning.scoped(path, project, model):
        if r["project"] == project:
            groups[r.get("strategy", "unlabeled")].append(r)
    return {name: measure(rows) for name, rows in sorted(groups.items())}


def replay(path, project, model, cases, vectors=False):
    require(isinstance(cases, list) and cases, "Supply held-out routing cases")
    valid = set(index())
    tests = []
    for case in cases:
        query = string(case["query"], "held-out query")
        route = case["expected"]
        require(query not in valid and route in valid, "Use a phrase and registered expected route")
        results = retrieval.search(path, project, model, query, vectors=vectors, limit=5)
        routes = [r["id"] if r["kind"] == "guide" else None for r in results]
        rank = routes.index(route)+1 if route in routes else None
        tests.append({"query": query, "expected": route, "rank": rank,
                      "route_version": learning.digest(topic(route))})
    return {"cases": tests, "top_one": sum(t["rank"] == 1 for t in tests)/len(tests),
            "top_five": sum(bool(t["rank"]) for t in tests)/len(tests),
            "mean_reciprocal_rank": sum(1/t["rank"] for t in tests if t["rank"])/len(tests),
            "passed": all(t["rank"] for t in tests), "suite": learning.digest(cases)}


def proposal(path, project, model, lesson, cases, vectors=False):
    event = next((e for e in learning.active(path, project, model) if e["version"] == lesson), None)
    require(event, "Only active, approved lessons can be proposed")
    report = replay(path, project, model, cases, vectors)
    route = event["route"]
    require(report["passed"] and any(t["expected"] == route for t in report["cases"]),
            "Replay failed or missing targeted route")
    return {"private_draft": True, "route": route, "base_version": learning.digest(topic(route)),
            "lesson_version": lesson, "evidence_version": event["evidence_version"],
            "problem": event["problem"], "change": event["attempt"],
            "limits": event.get("resolution", event["reason"]), "replay": report,
            "next": "Anonymize, add a behavioral regression, review the Git diff and obtain producer approval."}


def doctor():
    routes = {k: learning.digest(topic(k)) for k in index()}
    return {"routes": len(routes), "version": learning.digest(routes),
            "media": {cmd: bool(shutil.which(cmd)) for cmd in ("ffmpeg", "ffprobe")}}
