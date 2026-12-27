"""Versioned operations for one production. No provider requests or credential access."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from . import checkpoint, media, memory
from .plan import number, plan, require, string
from .prompt import compile_prompt


def identify(filename):
    path = Path(filename).resolve(strict=True)
    require(path.is_file() and path.stat().st_size, "Expected a nonempty media file")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(part)
    return {"file": str(path), "sha256": digest.hexdigest()}


def verify(asset):
    require(identify(asset["file"])["sha256"] == asset["sha256"],
            f"Media changed since registration: {asset['file']}")
    return asset["file"]


def amount(value):
    require(number(value, "credits") >= 0, "Negative credits")
    return value


def register(run, event):
    key = string(event["id"], "asset ID")
    require(key not in run["assets"], "Register a new asset ID for every version")
    asset = identify(event["file"])
    asset.update(role=string(event["role"], "asset role"),
                 approval=string(event["approval"], "asset permission and check"))
    if "source" in event:
        source = event["source"]
        job = run["jobs"][source["request"]]
        require(job["phase"] == "accepted", "Only a reviewed source can lend a frame")
        verify(job["media"])
        require(0 <= number(source["second"], "frame second") < job["report"]["duration_s"],
                "Frame lies outside the source")
        asset["source"] = dict(source, take=job["take"], clip=job["clip"])
    run["assets"][key] = asset


def relink(run, event):
    """Allow a path change across machines only for byte-identical originals."""
    takes = {j["take"]: j["media"] for j in run["jobs"].values() if "media" in j}
    require(event.get("assets") or event.get("takes"), "Supply media mappings")
    for kind, registry in (("assets", run["assets"]), ("takes", takes)):
        for key, filename in event.get(kind, {}).items():
            current = identify(filename)
            require(current["sha256"] == registry[key]["sha256"], f"{key}: content changed")
            registry[key].update(current)


def validate_inputs(run, card, row, state):
    refs = [(r["id"], r["role"]) for r in card["images"]]
    refs += [(p["element"], "element") for p in card["cast"].values() if p.get("element")]
    for key, role in refs:
        asset = run["assets"][key]
        require(asset["role"] == role, f"Wrong asset role for {key}")
        verify(asset)
        source = asset.get("source")
        if source:
            require(state[source["clip"]]["take"] == source["take"], "Stale source take")
            verify(run["jobs"][source["request"]]["media"])
    for parent, need in row["needs"]:
        verify(run["jobs"][state[parent]["selected"]]["media"])
        if need == "handoff":
            require(card.get("start_world") == state[parent]["world"],
                    "Opening world must match the reviewed handoff")
        if need == "look":
            require(any(run["assets"][key].get("source", {}).get("clip") == parent
                        for key, _ in refs), "Missing reviewed look")
        for image in card["images"]:
            if ((need.startswith("empty:") and image["role"] == "room"
                 and image["for"] == need[6:]) or
                    (need == "handoff" and image["role"] == "setup")):
                origin = run["assets"][image["id"]].get("source", {}).get("clip")
                # Accurate dialogue views can be retained from earlier in the chain.
                allowed = {parent}
                if row["route"] == "C" and image["role"] == "setup":
                    previous = run["jobs"][state[parent]["selected"]]["card"]
                    if any(r["id"] == image["id"] for r in previous["images"]):
                        allowed.add(origin)
                require(origin and origin in allowed, "Wrong source for room or setup")


def reserve(project, state, run, event):
    request = string(event["request"], "unique request ID")
    require(request not in run["jobs"], "Duplicate request")
    card = event["card"]
    key = card["clip"]
    row = plan(project, state)["clips"][key]
    require(row["status"] in ("ready", "repair"), f"Clip is {row['status']}")
    item = state.setdefault(key, {"credits": 0, "repairs": []})
    repair = row["status"] == "repair"
    target = []
    if repair:
        previous = run["jobs"][item["last"]]["card"]
        target = event["shots"]
        require(target == item["failed"] and target, "Repair exactly the failed shots")
        require([s["end"] for s in card["shots"]] == [s["end"] for s in previous["shots"]],
                "Preserve original cuts")
        for i, (before, after) in enumerate(zip(previous["shots"], card["shots"]), 1):
            require(i in target or before == after, "Preserve unaffected shots")
    else:
        require("shots" not in event, "Unexpected repair selection")
    compiled = compile_prompt(project, {k: v for k, v in state.items() if k != key}, card)
    validate_inputs(run, card, row, state)
    quote = amount(event["credits"])
    total = sum(j.get("charged", j["reserved"]) for j in run["jobs"].values())
    require(total + quote <= project["credit_budget"], "Credit budget exceeded")
    if target:
        compiled["prompt"]["shots"] = [compiled["prompt"]["shots"][n-1] for n in target]
        compiled["prompt"]["camera_rule"] = "Repair only the listed shots at their original cuts."
        compiled["repair_shots"] = target
        cuts = [0] + [s["end"] for s in card["shots"]]
        compiled["source_seconds"] = compiled.pop("seconds")
        compiled["repair_windows"] = [[cuts[i-1], cuts[i]] for i in target]
        compiled["seconds"] = sum(end-start for start, end in compiled["repair_windows"])
        if compiled["seconds"] < project["model"]["min_s"]:
            compiled["warnings"].append("Allow handles for the provider minimum and trim back to the repair window.")
        compiled["base_take"] = item.get("last_take")
    job = {"clip": key, "phase": "reserved", "reserved": quote, "shots": target,
           "authorization": string(event["authorization"], "authorization reference"),
           "card": card, "package": compiled}
    if "context" in event:
        require(isinstance(event["context"], dict) and len(json.dumps(event["context"],
                ensure_ascii=False)) <= 12000, "Expected a bounded context pack")
        job["context"] = event["context"]
    run["jobs"][request] = job
    item.update(status="running", job=request, reserved=quote,
                borrowed={source: state[source]["take"] for source, _ in row["needs"]})
    return compiled


def fail(item, request, reason, shots):
    item.pop("job")
    item.update(status="repair", failed=shots, reason=reason, last=request)


def reconcile(state, run, event):
    request = event["request"]
    job = run["jobs"][request]
    item = state[job["clip"]]
    require(job["phase"] in ("reserved", "running") and item.get("job") == request,
            "Already reconciled or stale request")
    phase = event["phase"]
    require(phase in ("running", "succeeded", "cancelled", "failed"), "Unknown provider status")
    provider = string(event["provider_job"], "provider job ID")
    require(job.get("provider_job", provider) == provider, "Job ID changed")
    require(all(j is job or j.get("provider_job") != provider for j in run["jobs"].values()),
            "Provider job used by another request")
    job.update(provider_job=provider, phase=phase)
    if phase == "running":
        return
    job["charged"] = amount(event["charged"])
    item.pop("reserved")
    if job["shots"]:
        item["repairs"].append({"shot": ",".join(map(str, job["shots"])),
                                "reason": item["reason"], "credits": job["charged"]})
    else:
        item["credits"] = job["charged"]
    if phase != "succeeded":
        reason = string(event["reason"], "provider result")
        job["reason"] = reason
        fail(item, request, reason, job["shots"] or list(range(1, len(job["card"]["shots"])+1)))
        return
    take = string(event["take"], "take ID")
    require(all(other.get("take") != take for other in run["jobs"].values()), "Reused take ID")
    job.update(take=take, media=identify(event["file"]), phase="review")


def review(project, state, run, event):
    request = event["request"]
    job = run["jobs"][request]
    key = job["clip"]
    item = state[key]
    retain = event["action"] == "retain"
    if retain:
        require(job["phase"] == "rejected" and item["status"] == "repair"
                and len(item["repairs"]) == 2, "Retain only a reviewed take at the retry limit")
        item["unresolved"] = string(event["unresolved"], "remaining defects")
    else:
        require(job["phase"] == "review" and item.get("job") == request, "No pending review")
    require(job["take"] == event["take"], "Review must name this exact take")
    file = verify(job["media"])
    report = media.evaluate(project, job["card"], file, event.get("words"))
    evidence = string(event["evidence"], "review findings and manual checks")
    failed = event["failed"]
    require(isinstance(failed, list) and all(type(i) is int and 1 <= i <= len(job["card"]["shots"])
            for i in failed) and failed == sorted(set(failed)), "Invalid failed shots")
    job.update(report=report, evidence=evidence, reviewer=string(event["reviewer"], "reviewer"))
    if failed:
        require(not retain, "Record remaining defects separately")
        job.update(phase="rejected", failed=failed)
        item["last_take"] = job["take"]
        fail(item, request, evidence, failed)
        return report
    observed = event["observed"]
    require(isinstance(observed["world"], dict) and observed["world"], "Record the observed world")
    require(isinstance(observed["outfits"], dict), "Record actual wardrobe")
    for field in ("setting", "lighting", "color", "end", "last_view"):
        item[field] = string(observed[field], field)
    item.update(world=observed["world"], outfits=observed["outfits"], ready=observed["ready"],
                selected=request, take=job["take"], evidence=evidence, status="reviewed")
    for field in ("job", "failed", "reason", "last", "last_take"):
        item.pop(field, None)
    job["phase"] = "accepted"
    return report


def apply(previous, event):
    """Pure transition apart from reading operator-supplied local files."""
    action = event["action"]
    result = None
    if previous is None:
        require(action == "begin", "First event must begin a production")
        project = event["project"]
        amount(project["credit_budget"])
        state, run = {}, {"assets": {}, "jobs": {}}
    else:
        data = deepcopy(previous)
        project, state, run = data["project"], data["state"], data["production"]
        if action == "asset":
            register(run, event)
        elif action == "relink":
            relink(run, event)
        elif action == "reserve":
            result = reserve(project, state, run, event)
        elif action == "void":
            # A request confirmed never submitted has no provider ID or charge.
            job = run["jobs"][event["request"]]
            require(job["phase"] == "reserved" and event["never_submitted"] is True,
                    "Reconcile submitted jobs with the provider")
            job.update(phase="void", charged=0, reason=string(event["reason"], "confirmation"))
            item = state[job["clip"]]
            item.pop("reserved")
            item.pop("job")
            item["status"] = "repair" if job["shots"] else "pending"
        elif action == "sync":
            reconcile(state, run, event)
        elif action in ("review", "retain"):
            result = review(project, state, run, event)
        elif action == "reject":
            key = event["clip"]
            item = state[key]
            require(item["status"] == "reviewed" and item["take"] == event["take"],
                    "Reject the selected take only")
            require(not any(key in other.get("borrowed", {}) and other["status"] != "pending"
                            for other in state.values()), "Replan dependent work before replacing its source")
            request = item["selected"]
            job = run["jobs"][request]
            shots = event["failed"]
            require(isinstance(shots, list) and shots and all(type(i) is int and
                    1 <= i <= len(job["card"]["shots"]) for i in shots)
                    and shots == sorted(set(shots)), "Invalid failed shots")
            reason = string(event["reason"], "producer feedback")
            job.update(phase="rejected", failed=shots, rejection=reason,
                       rejected_by=string(event["reviewer"], "producer"))
            item = state[key] = {k: item[k] for k in ("credits", "repairs", "borrowed")}
            item.update(last_take=event["take"], status="repair", last=request,
                        failed=shots, reason=reason)
        elif action == "approve":
            item = state[event["clip"]]
            require(item["status"] == "reviewed" and item["take"] == event["take"],
                    "Approve the current reviewed take only")
            require("approval" not in item, "Take is already approved")
            verify(run["jobs"][item["selected"]]["media"])
            item.update(approval=item["take"], approver=string(event["reviewer"], "producer"))
        else:
            raise ValueError("Unknown production event")
    payload = checkpoint.snapshot(project, state, managed=True)
    payload["production"] = run
    payload["event"] = {"action": action, "at": datetime.now(timezone.utc).isoformat(),
                        **{k: event[k] for k in ("id", "request", "clip", "take") if k in event}}
    return payload, result


def load(path, project):
    if isinstance(path, Path):
        return checkpoint.restore(path.with_name("runs.sqlite"), project)
    return path.restore(project)


def advance(path, project, revision, event):
    previous = None
    if revision != 1:
        row = load(path, project)
        require(row["revision"] + 1 == revision, "Stale checkpoint revision")
        previous = row["payload"]
    payload, result = apply(previous, event)
    if isinstance(path, Path):
        receipt = checkpoint.save(path.with_name("runs.sqlite"), project, payload, revision)
    else:
        receipt = path.save(project, payload, revision)
    return dict(receipt, event=payload["event"], credits_committed=payload["credits"],
                over_budget=payload["credits"] > payload["project"]["credit_budget"], result=result)


def status(row, *, audit=False):
    payload = row["payload"]
    project, state = payload["project"], payload["state"]
    run = payload["production"]
    schedule = plan(project, state)["clips"]
    issues = []
    if audit:
        for key, asset in [(k, v) for k, v in run["assets"].items()] + [
                (v["take"], v["media"]) for v in run["jobs"].values() if "media" in v]:
            try:
                verify(asset)
            except (OSError, ValueError):
                issues.append(key)
    spent = sum(j.get("charged", 0) for j in run["jobs"].values())
    for key, clip in schedule.items():
        item = state.get(key, {})
        if "job" in item:
            job = run["jobs"][item["job"]]
            clip.update(request=item["job"], provider_job=job.get("provider_job"), status=job["phase"])
        for field in ("take", "failed", "reason", "unresolved", "approval"):
            if field in item:
                clip[field] = item[field]
    return {"revision": row["revision"], "clips": schedule, "spent": spent,
            "reserved": payload["credits"] - spent,
            "available": project["credit_budget"] - payload["credits"],
            "media_problems": issues if audit else None}


def link_experience(path, entry):
    """Copy observed facts from a settled request, leaving interpretation to the operator."""
    if "request" not in entry:
        return entry
    payload = load(path, entry["project"])["payload"]
    job = payload["production"]["jobs"][entry["request"]]
    require(job["phase"] in ("accepted", "rejected", "failed", "cancelled"), "Unfinished job")
    require(not any(r.get("request") == entry["request"] and r["project"] == entry["project"]
                    for r in memory.history(path, project=entry["project"])),
            "Job outcome already recorded")
    record = dict(entry)
    details = {"clip": job["clip"], "model": payload["project"]["model"]["name"],
               "credits": job["charged"]}
    if "take" in job:
        details.update(take=job["take"], media_sha256=job["media"]["sha256"],
                       findings=job["report"]["findings"])
    if "context" in job:
        sources = job["context"].get("sources", [])
        versions = {(s["id"], s.get("version")) for s in sources}
        for hit in entry.get("retrieval", []):
            require(hit["verdict"] == "missing" or (hit["id"], hit["version"]) in versions,
                    "Retrieval feedback references a source outside the saved context")
        details["context_chars"] = len(json.dumps(job["context"], ensure_ascii=False))
    for field, value in details.items():
        require(field not in record or record[field] == value, f"Mismatched job {field}")
        record[field] = value
    return record
