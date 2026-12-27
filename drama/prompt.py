"""Build a video prompt from a private project and a structured clip card."""
import re

from .plan import number, plan, require, string

NEGATIVE = re.compile(r"\b(?:no|not|never|without|don['’]t|avoid)\b", re.I)
MOTION = re.compile(r"\b(?:slow(?:ly)?|lingering|cinematic|stare|freeze|hold|holds)\b", re.I)


def instructions(value, name):
    string(value, name)
    require(not NEGATIVE.search(value), f"{name}: describe what is present in positive terms")
    require(not re.search(r'[\[\]"]', value), f"{name}: unresolved slot or quoted direction")
    return value


def references(project, card, row):
    refs = card["images"]
    require(isinstance(refs, list), "Expected ordered images")
    model = project["model"]
    require(len(refs) <= model["image_limit"], "Model image limit exceeded")
    require(len(refs) or model["mode"] != "omni_reference", "Mode requires a real image")
    used, roles, descriptions = set(), {}, []
    for i, ref in enumerate(refs, 1):
        asset = string(ref["id"], "image ID")
        role = ref["role"]
        require(asset not in used and ref["checked"] is True, "Duplicate or unchecked image")
        used.add(asset)
        require(role in ("room", "setup", "face", "outfit", "hair", "prop", "product"),
                f"Unknown image role {role}")
        owner = ref.get("for", "")
        if role in ("face", "outfit", "hair"):
            require(owner in card["cast"], f"Unknown {role} owner")
        elif role == "room":
            require(owner in row["places"] and ref.get("empty") is True,
                    "Returning room must be empty")
        elif role != "prop":
            require(owner == "", f"Unexpected owner for {role}")
        if role in ("setup", "room", "face"):
            require(ref.get("corrected") is True and ref.get("full_frame") is True,
                    f"{role}: use a corrected full frame")
        if role == "outfit":
            require(ref.get("clothes_only") is True, "Wardrobe must be clothes-only")
        roles.setdefault((role, owner), []).append(ref)
        descriptions.append(f"@image{i} " + instructions(ref["job"], "reference job"))
    linked = row["route"] in ("C", "D")
    setups = roles.get(("setup", ""), [])
    require(len(setups) == int(linked), "Exactly one setup for a continuation only")
    if row["route"] == "D":
        require(setups[0].get("last_usable") is True, "Action needs the last usable setup")
    rooms = {asset[6:] for _, asset in row["needs"] if asset.startswith("empty:")}
    require({owner for role, owner in roles if role == "room"} == rooms,
            "Use only the required cleaned location views")
    require(len(roles.get(("product", ""), [])) == int("product" in card),
            "Attach one product image exactly when present")
    elements = []
    for name, person in card["cast"].items():
        instructions(name, "cast name")
        face = len(roles.get(("face", name), []))
        element = person.get("element")
        require(face + int(bool(element)) == 1, f"{name}: provide exactly one face source")
        require(len(roles.get(("outfit", name), [])) == 1, f"{name}: one flat lay required")
        require(not (face and ("hair", name) in roles), "Face still already supplies hair")
        if element:
            require(not linked or person.get("new_look") is True,
                    f"{name}: linked parts use a face still unless introducing a look")
            require(element not in used, "Duplicate element source")
            used.add(element)
            elements.append(f"<<<{instructions(element, 'element')}>>> supplies {name}'s face and build only.")
    return " ".join(descriptions), " ".join(elements)


def spoken_text(line):
    """Apply approved pronunciation spellings once to this line only."""
    original = string(line["text"], "locked line")
    changes = line.get("pronunciations", {})
    if not changes:
        return original
    require(isinstance(changes, dict), "Expected pronunciation mapping")
    for term, item in changes.items():
        string(term, "original term")
        string(item.get("approval"), "producer approval for pronunciation")
        spelling = string(item["spelling"], "phonetic spelling")
        require('"' not in spelling and "\n" not in spelling, "Invalid phonetic spelling")
    pattern = r"(?<!\w)(?:" + "|".join(map(re.escape, sorted(changes, key=len, reverse=True))) + r")(?!\w)"
    require(set(re.findall(pattern, original)) == set(changes), "Missing or overlapping pronunciation term")
    return re.sub(pattern, lambda m: changes[m[0]]["spelling"], original)


def compile_prompt(project, state, card):
    schedule = plan(project, state)
    key = card["clip"]
    row = schedule["clips"][key]
    require(row["status"] == "ready", f"{key} unavailable: {row['status']} {row['blocked_by']}")
    clip = next(c for c in project["clips"] if c["id"] == key)
    duration = number(card["seconds"], "seconds")
    model = project["model"]
    require(model["min_s"] <= duration <= model["max_s"], "Outside verified duration limits")
    refs, elements = references(project, card, row)
    cast = card["cast"]
    outfits = {name: instructions(data["outfit"], "outfit") for name, data in cast.items()}
    spoken = {line["id"]: line for line in project["script"]}
    views, timed, warnings, speakers, assigned = [], [], [], [], []
    start = 0
    product_seen = False
    require(card["shots"], "At least one shot required")
    for n, shot in enumerate(card["shots"], 1):
        end = number(shot["end"], "shot end")
        require(start < end <= duration, f"Shot {n}: invalid end")
        if end - start < 3:
            warnings.append(f"Shot {n}: check readability below 3 seconds")
        view = instructions(shot["view"], "shot view")
        views.append(view)
        lens = number(shot["mm"], "lens")
        require(lens > 0, "Lens must be positive")
        people = shot["visible"]
        require(isinstance(people, list) and set(people) <= cast.keys(), "Unknown visible cast")
        clothes = ", ".join(f"{p} in {outfits[p]}" for p in people)
        action = instructions(shot["action"], "shot action")
        move = instructions(shot["camera"], "camera")
        require(not MOTION.search(" ".join((move, action, view))), "Describe real-time movement")
        parts = [f"Shot {n} ({start:g}-{end:g}s). {view}, {lens:g} mm. {move}.", clothes + "." if clothes else "", action]
        if "product" in shot:
            product_seen = True
            require("product" in card and 35 <= lens <= 50, "Product needs a 35–50 mm lens and asset")
            parts.append(instructions(shot["product"], "product placement"))
            parts.append("Deep focus. " + ("Face and pack on one plane." if people else "Product insert."))
        available = min(end, duration - 1) - max(start, 1)
        speech = 0
        for line_id in shot.get("lines", []):
            line = spoken[line_id]
            assigned.append(line_id)
            speaker = line["speaker"]
            require(speaker in project["voices"], f"Missing voice for {speaker}")
            if speaker not in speakers:
                speakers.append(speaker)
            mode = line.get("mode", "dialogue")
            require(mode in ("dialogue", "narration", "offscreen"), "Unknown speech mode")
            require(mode != "dialogue" or speaker in people, "On-camera speaker must be visible")
            text = spoken_text(line)
            rate = 2.2 if mode == "narration" else 2.5
            estimate = number(line.get("performed_s", len(text.split()) / rate), "speech duration")
            require(estimate > 0, "Speech duration must be positive")
            speech += estimate
            label = {"dialogue": "", "offscreen": ", heard beside the camera",
                     "narration": ", voiceover with lips closed"}[mode]
            parts.append(f'{speaker}{label}: "{text}"')
        if speech:
            require(speech <= available + 1e-8, f"Shot {n}: split on a beat to fit the speech margins")
            if max(start, 1) + speech > duration - 1.5 + 1e-8:
                warnings.append("Speech fits the 1 s minimum. Aim for 1.5 s at the tail.")
        if n == len(card["shots"]):
            parts.append("Final frame. " + instructions(card["end"], "end state"))
        else:
            parts.append("Hard cut.")
        timed.append(" ".join(part for part in parts if part))
        start = end
    require(start == duration, "Shots must fill the clip exactly")
    require(assigned == clip["lines"], "Spoken line IDs must match locked clip order exactly")
    require(product_seen == ("product" in card), "Unused product")
    if len(card["images"]) > 6:
        warnings.append("Review reference load above six images")
    if "continues" in clip:
        prev = state[clip["continues"]]
        require(views[0] != prev["last_view"], "Use a fresh opening view")
        require(card["start"] == prev["end"], "Start must match the reviewed end state")
        for name, outfit in outfits.items():
            old = prev["outfits"].get(name)
            if old and old != outfit:
                string(cast[name].get("change_reason"), "visible reason for wardrobe change")
        for field in ("lighting", "color", "setting"):
            require(card[field] == prev[field], f"Continuity changed: {field}")
    has_new = len(row["places"]) > sum(a.startswith("empty:") for _, a in row["needs"])
    require(("environment" in card) == (has_new and row["route"] in ("A", "B")),
            "Describe only newly introduced locations in environment")
    style = instructions(card["style"], "style")
    require(not MOTION.search(style), "Use concrete style and natural speed")
    out = {"style": style}
    if cast:
        out["wardrobe"] = ". ".join(f"{name} wears {look}" for name, look in outfits.items())
    if "environment" in card:
        out["environment"] = instructions(card["environment"], "environment")
    if refs:
        out["reference_images"] = refs
    if elements:
        out["elements"] = elements
    if product_seen:
        out["product_rule"] = ("Exactly one pack, whole in frame, front label sharp, readable and facing camera. "
                               + instructions(card["product"], "product scale"))
    out["setting"] = instructions(card["setting"], "setting")
    out["blocking"] = instructions(card["start"], "start state")
    for field in ("prop_states", "lighting", "color"):
        if field != "prop_states" or field in card:
            out[field] = instructions(card[field], field)
    top, bottom = schedule["safe_height"]
    out["camera_rule"] = f"Exactly {len(timed)} shots from the specified angles. End on shot {len(timed)}."
    out["motion_quality"] = "Normal real-life speed. Begin and cut during movement."
    out["framing"] = f"{project['aspect']}. Faces, hands, labels and action within {top}% to {bottom}% of height."
    out["silence_rule"] = "The first and last second carry natural sound only. People keep moving."
    out["eyeline_rule"] = instructions(card["eyelines"], "eyelines")
    out["performance_rule"] = ("Speak each quoted line in full, exactly once and in order. "
                               "Match each person's approved identity throughout. " +
                               instructions(card["acting"], "acting"))
    out["shots"] = timed
    out["audio"] = "Dialogue and natural location sound only. " + instructions(card["sound"], "sound")
    for person in speakers:
        out["audio"] += f" {person} voice: " + instructions(project["voices"][person], "voice")
    return {"prompt": out, "outfits": outfits, "warnings": warnings, "images": [r["id"] for r in card["images"]],
            "seconds": duration, "last_view": views[-1]}
