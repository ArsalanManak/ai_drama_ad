"""Versioned local production runs. A revision records inputs and the exact approved sources."""
import json
import hashlib
import os
import re
from tempfile import mkstemp

from .plan import number, plan, require


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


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


def profile(root, name):
    """Allow one portable path component at a time, including on Windows."""
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", name)
            and not name.endswith(".")
            and not re.fullmatch(r"CON|AUX|PRN|NUL|COM[1-9]|LPT[1-9]", name.split(".")[0], re.I),
            "Invalid profile or project ID")
    folder = root / name
    require(not folder.is_symlink() and folder.resolve().parent == root.resolve(),
            "Unexpected checkpoint path")
    return folder


def latest(folder):
    return max((int(f.stem) for f in folder.glob("*.json")
                if re.fullmatch(r"[0-9]{8}", f.stem)), default=0)


def save(path, project_id, payload, revision):
    """Publish complete JSON only. A competing writer cannot overwrite a revision."""
    folder = profile(path, project_id)
    require(type(revision) is int and 1 <= revision <= 99999999, "Invalid revision")
    require(revision == latest(folder) + 1, "Stale checkpoint revision")
    if revision > 1:
        transition(restore(path, project_id, revision-1)["payload"], payload)
    row = {"revision": revision, "payload": payload}
    text = json.dumps(row, indent=2, ensure_ascii=False, allow_nan=False)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, name = mkstemp(dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        destination = folder / f"{revision:08}.json"
        if os.name == "nt":
            os.rename(name, destination)  # Windows refuses to replace an existing name.
        else:
            os.link(name, destination)
    except FileExistsError:
        raise ValueError("Stale checkpoint revision") from None
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return {"revision": revision, "script_version": payload["script_version"]}


def restore(path, project_id, revision=None):
    folder = profile(path, project_id)
    if revision is None:
        revision = latest(folder)
    require(type(revision) is int and 1 <= revision <= 99999999, "Unknown revision")
    file = folder / f"{revision:08}.json"
    require(file.is_file() and not file.is_symlink(), "Unknown revision")
    row = json.loads(file.read_text(encoding="utf-8"))
    payload = row["payload"]
    require(row["revision"] == revision and payload["script_version"] == digest(payload["project"]["script"]),
            "Checkpoint revision or script mismatch")
    return row
