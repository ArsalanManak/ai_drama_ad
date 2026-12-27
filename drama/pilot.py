"""A synthetic two-clip rehearsal. Never connects to a service or records real approval."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from . import delivery, media, production
from .routing import ROOT, read_json


def fixture():
    project = read_json(ROOT / "examples/project.json")
    project.update(clips=project["clips"][:2], credit_budget=8)
    linked = read_json(ROOT / "examples/dialogue.json")
    first = deepcopy(linked)
    first.update(clip="1.1", environment="Worn green bench beside a tall east window.")
    first["images"] = first["images"][1:]
    first["shots"][0].update(lines=["L1"], view="Wide from the counter")
    first["shots"] = first["shots"][:1]
    first["shots"][0]["end"] = 8
    first["end"] = linked["start"]
    first["prop_states"] = "The brass key stays in Jo's right hand."
    first["sound"] = "Distant fan belt ticking."
    linked["start_world"] = {"Jo": {"hand": "right", "object": "key", "position": "bench left"}}
    return project, first, linked


def rehearsal(folder):
    """Write a complete fictional sequence under a new private directory."""
    folder = Path(folder).resolve()
    folder.mkdir(mode=0o700, parents=True)
    project, first, linked = fixture()
    film = "rehearsal"
    path = folder / "experiences.jsonl"
    source = str(folder / "pattern.mp4")
    media.run("ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", "testsrc2=s=90x160:r=20:d=8",
              "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=8", "-c:v", "mpeg4", "-c:a", "aac", source)
    image = str(folder / "reference.png")
    media.run("ffmpeg", "-v", "error", "-n", "-i", source, "-frames:v", "1", "-threads", "1", image)
    revision = 0

    def send(action, **fields):
        nonlocal revision
        revision += 1
        event = {"action": action, **fields}
        (folder / f"{revision:02d}-{action}.json").write_text(json.dumps(event, indent=2), encoding="utf-8")
        return production.advance(path, film, revision, event)

    def observed(card, world):
        return dict(setting=card["setting"], lighting=card["lighting"], color=card["color"],
                    outfits={"Jo": card["cast"]["Jo"]["outfit"]}, last_view=card["shots"][-1]["view"],
                    world=world, end=card["end"], ready=["handoff"])

    send("begin", project=project)
    for ref in first["images"]:
        send("asset", id=ref["id"], role=ref["role"], file=image, approval="fixture only")
    send("reserve", request="one", card=first, credits=3, authorization="simulation")
    send("sync", request="one", provider_job="sim-1", phase="running")
    send("sync", request="one", provider_job="sim-1", phase="succeeded", take="a", file=source, charged=2)
    send("review", request="one", take="a", reviewer="simulation", failed=[],
         evidence="Synthetic fixture with silent audio", observed=observed(first, linked["start_world"]))
    send("approve", clip="1.1", take="a", reviewer="simulation")
    send("asset", id="wide-a", role="setup", file=image, approval="fixture only",
         source={"request": "one", "second": 0})
    send("reserve", request="two", card=linked, credits=3, authorization="simulation")
    send("sync", request="two", provider_job="sim-2", phase="succeeded", take="b", file=source, charged=3)
    send("review", request="two", take="b", reviewer="simulation", failed=[2],
         evidence="Simulated hand continuity defect in shot two")
    fixed = deepcopy(linked)
    fixed["shots"][1]["action"] = "Jo places the brass key on the bench with her right hand."
    send("reserve", request="fix", card=fixed, shots=[2], credits=2, authorization="simulation")
    repaired = str(folder / "fixed.mp4")
    replacements = {"2": {"file": source, "usable": [0, 3.5]}}
    (folder / "patch.json").write_text(json.dumps(replacements), encoding="utf-8")
    delivery.splice(production.load(path, film), "fix", replacements, repaired)
    send("sync", request="fix", provider_job="sim-3", phase="succeeded", take="c", file=repaired, charged=1)
    send("review", request="fix", take="c", reviewer="simulation", failed=[],
         evidence="Synthetic patch and audio stream checked", observed=observed(fixed, {"key": "bench"}))
    row = production.load(path, film)
    edit = {"editor": "simulation", "clips": {
        "1.1": {"take": "a", "usable": [0, 7], "lines": [{"id": "L1", "time": [1, 3]}]},
        "1.2": {"take": "c", "usable": [0, 8], "lines": [{"id": "L2", "time": [1, 3]}]}}}
    (folder / "edit.json").write_text(json.dumps(edit, indent=2), encoding="utf-8")
    manifest = delivery.deliver(row, edit, folder / "output")
    return {"synthetic": True, "revisions": revision, "status": production.status(row, audit=True),
            "manifest": manifest}


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("--keep", type=Path, help="Use a new private directory for the fictional pilot")
    args = cli.parse_args()
    with TemporaryDirectory() as tmp:
        print(json.dumps(rehearsal(args.keep or Path(tmp) / "fixture"), indent=2))
