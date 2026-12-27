"""Dependency and take checks. Input order is story order, not launch order."""
from math import isfinite


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, name):
    require(type(value) in (int, float) and isfinite(value), f"Invalid number for {name}")
    return value


def string(value, name):
    require(isinstance(value, str) and value.strip(), f"Missing {name}")
    return value


def profile(project):
    model = project["model"]
    string(model["name"], "producer-selected model")
    string(model["mode"], "model mode")
    string(model["verified"], "model limits check")
    require(0 < number(model["min_s"], "min_s") <= number(model["max_s"], "max_s"),
            "Invalid clip duration limits")
    require(type(model["image_limit"]) is int and model["image_limit"] >= 0,
            "Invalid image limit")
    ratio = string(project["aspect"], "aspect ratio")
    require(ratio in model["ratios"], "Unsupported aspect ratio")
    band = project.get("safe_height", [15, 85] if ratio == "9:16" else None)
    require(isinstance(band, list) and len(band) == 2 and
            0 <= number(band[0], "top") < number(band[1], "bottom") <= 100,
            "Specify protected height as [top, bottom] in percent")
    return band


def take_state(key, item):
    status = item.get("status", "pending")
    require(status in ("pending", "running", "repair", "reviewed"), f"{key}: invalid status")
    repairs = item.get("repairs", [])
    require(isinstance(repairs, list) and len(repairs) <= 2, f"{key}: two repairs per clip")
    for repair in repairs:
        string(repair["shot"], "specific failed shot")
        string(repair["reason"], "defect")
    require(status != "pending" or not repairs, f"{key}: declare repair or review status")
    require(isinstance(item.get("ready", []), list), f"{key}: expected ready asset list")
    if status == "running":
        string(item["job"], "single active job ID")
    else:
        require("job" not in item, f"{key}: job still active")
    if status == "reviewed":
        for field in ("take", "end", "last_view", "evidence"):
            string(item[field], f"{key} {field}")
    if "approval" in item:
        require(status == "reviewed" and item["approval"] == item["take"],
                f"{key}: approval must match the reviewed take")
    if status == "repair" and len(repairs) == 2:
        return "report"
    return status


def plan(project, state):
    band = profile(project)
    require(isinstance(state, dict), "Expected a checkpoint object")
    require(isinstance(project["clips"], list) and project["clips"], "Empty project")
    rows, states, tails, first, lines = {}, {}, {}, {}, []
    jobs = set()
    for clip in project["clips"]:
        key = string(clip["id"], "clip ID")
        require(key not in rows, f"Duplicate clip {key}")
        locations = clip["places"]
        require(isinstance(locations, list) and locations, f"{key}: missing places")
        for place in locations:
            string(place, "location")
        require(len(set(locations)) == len(locations), f"{key}: duplicate place")
        prev = clip.get("continues")
        waits, blockers = [], []
        if prev is not None:
            require(prev in rows, f"{key}: continuation needs an earlier clip")
            root = rows[prev]["chain"]
            require(tails[root] == prev, f"{key}: continuation skips the current tail")
            require(rows[prev]["places"][-1] == locations[0] and len(locations) == 1,
                    f"{key}: continuing moment needs the previous ending location")
            require(clip["kind"] in ("dialogue", "action"), f"{key}: invalid continuation")
            route = "C" if clip["kind"] == "dialogue" else "D"
            waits.append((prev, "handoff"))
            if "approval" not in state.get(root, {}):
                blockers.append(f"{root}:producer-approval")
        else:
            root = key
            route = "A"
            for place in locations:
                if place in first:
                    route = "B"
                    waits.append((first[place], "empty:" + place))
                else:
                    first[place] = key

        if "same_day" in clip:
            choice = clip["same_day"]
            source = choice["from"]
            require(source in rows and prev is None, f"{key}: invalid same-day source")
            string(choice["reason"], "same-day dependency reasoning")
            require(choice["mode"] in ("reuse-assets", "borrow-look"), "Invalid same-day mode")
            if choice["mode"] == "borrow-look":
                waits.append((source, "look"))

        for source, asset in waits:
            if states[source] != "reviewed" or asset not in state[source].get("ready", []):
                blockers.append(f"{source}:{asset}")

        tails[root] = key
        item = state.get(key, {})
        status = states[key] = take_state(key, item)
        if status == "running":
            require(item["job"] not in jobs, "Job assigned to more than one clip")
            jobs.add(item["job"])
        if status == "reviewed" and root == key and "approval" not in item:
            status = "awaiting-approval"
        if blockers:
            require(states[key] == "pending", f"{key}: started before {blockers} cleared")
            status = "waiting"
        elif status == "pending":
            status = "ready"
        ids = clip["lines"]
        require(isinstance(ids, list), f"{key}: expected line IDs")
        lines.extend(ids)
        rows[key] = dict(route=route, chain=root, places=locations, status=status,
                         needs=waits, blocked_by=blockers)
    require(not set(state).difference(rows), "Checkpoint contains unknown clip IDs")
    expected = [string(line["id"], "line ID") for line in project["script"]]
    require(len(set(expected)) == len(expected) and lines == expected,
            "Assign each locked line exactly once in script order")
    return dict(safe_height=band, clips=rows)
