"""Conform operator-selected intervals without changing framing or the locked text."""
from fractions import Fraction
from pathlib import Path
import json
from tempfile import TemporaryDirectory

from .media import run
from .plan import number, plan, require, string
from .production import identify, verify


def interval(pair, length):
    start, end = pair
    require(0 <= number(start, "in") < number(end, "out") <= length, "Invalid usable interval")
    return start, end


def stamp(seconds):
    minutes, ms = divmod(round(seconds*1000), 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{ms//1000:02},{ms%1000:03}"


def timeline(row, edit):
    payload = row["payload"]
    project, state, jobs = payload["project"], payload["state"], payload["production"]["jobs"]
    schedule = plan(project, state)["clips"]
    lines = {line["id"]: line["text"] for line in project["script"]}
    require(set(edit["clips"]) == set(schedule), "Include every clip exactly once")
    cuts, cues, sources = [], [], []
    offset = 0
    for clip in project["clips"]:
        key = clip["id"]
        require(schedule[key]["status"] == "reviewed", f"{key} needs review or approval")
        item, choice = state[key], edit["clips"][key]
        require(item["take"] == choice["take"], "Edit refers to a stale take")
        job = jobs[item["selected"]]
        report = job["report"]
        require(not {"missing-audio", "aspect-mismatch"}.intersection(report["findings"]),
                "Conform aspect and sound before assembly")
        sources.append(verify(job["media"]))
        start, end = interval(choice["usable"], report["duration_s"])
        timings = choice.get("lines", [])
        require([c["id"] for c in timings] == clip["lines"], "Caption IDs must match locked lines")
        prev = start
        for c in timings:
            a, b = interval(c["time"], end)
            require(a >= prev and round(1000*(offset+a-start)) < round(1000*(offset+b-start)),
                    "Overlapping or empty caption")
            prev = b
            cues.append(f"{len(cues)+1}\n{stamp(offset+a-start)} --> {stamp(offset+b-start)}\n"
                        + lines[c["id"]] + "\n")
        cuts.append(dict(clip=key, take=item["take"], source_sha256=job["media"]["sha256"],
                         usable=[start, end], starts=offset, duration=report["duration_s"],
                         unused=[j["take"] for j in jobs.values()
                                 if j["clip"] == key and "take" in j and j["take"] != item["take"]],
                         findings=report["findings"], unresolved=item.get("unresolved")))
        offset += end-start
    return {"revision": row["revision"], "script_version": payload["script_version"],
            "editor": string(edit["editor"], "editor"), "clips": cuts,
            "runtime": offset, "credits": payload["credits"], "aspect": project["aspect"],
            "safe_height": plan(project, state)["safe_height"],
            "review": "Watch the full export with sound, muted and audio alone before release."}, sources, cues


def conform(sources, intervals, output):
    args = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    # concat resets the filter time base. Declare the first source cadence
    # explicitly so MP4 includes the final sample duration.
    rate = run("ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0",
               "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
               str(Path(sources[0]).resolve(strict=True))).stdout.strip()
    require(rate and rate != "0/0" and 0 < Fraction(rate) <= 240, "Check source frame rate")
    filters, pads = [], []
    for i, (src, (a, b)) in enumerate(zip(sources, intervals, strict=True)):
        args += ["-protocol_whitelist", "file", "-i", str(Path(src).resolve(strict=True))]
        filters += [f"[{i}:v:0]trim=start={a}:end={b},setpts=PTS-STARTPTS,format=yuv420p[v{i}]",
                    f"[{i}:a:0]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,"
                    f"aresample=48000,aformat=channel_layouts=stereo[a{i}]"]
        pads.append(f"[v{i}][a{i}]")
    filters.append("".join(pads) + f"concat=n={len(sources)}:v=1:a=1[v][a]")
    run(*args, "-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]",
        "-r", rate, "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(output.resolve()),
        timeout=max(180, 20 * sum(b-a for a, b in intervals)))
    probe = json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                           "-of", "json", str(output.resolve())).stdout)
    actual = float(probe["format"]["duration"])
    require(abs(actual - sum(b-a for a, b in intervals)) <= .15,
            "Export duration drift. Check frame boundaries and audio lengths.")
    return actual


def deliver(row, edit, folder):
    manifest, sources, cues = timeline(row, edit)
    dest = Path(folder).resolve()
    require(not dest.exists(), "Choose a new delivery directory")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as scratch:
        stage = Path(scratch) / "delivery"
        stage.mkdir()
        movie = stage / "assembly.mp4"
        manifest["export_seconds"] = conform(sources, [c["usable"] for c in manifest["clips"]], movie)
        manifest["export_sha256"] = identify(movie)["sha256"]
        if cues:
            (stage / "captions.srt").write_text("\n".join(cues), encoding="utf-8")
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                                             encoding="utf-8")
        stage.rename(dest)
    return manifest


def splice(row, request, replacements, output):
    """Use the rejected take for all unaffected intervals and cut back on the same boundaries."""
    jobs = row["payload"]["production"]["jobs"]
    job = jobs[request]
    require(job["phase"] in ("reserved", "running") and job["shots"], "No open shot repair")
    base_take = job["package"]["base_take"]
    base = next((j for j in jobs.values() if base_take and j.get("take") == base_take), None)
    require(base and base["phase"] == "rejected", "A reviewed base take is required")
    source = verify(base["media"])
    require(set(replacements) == {str(i) for i in job["shots"]}, "Replace only the failed shots")
    files, times = [], []
    start = 0
    for i, shot in enumerate(job["card"]["shots"], 1):
        end = shot["end"]
        patch = replacements.get(str(i))
        if patch is None:
            files.append(source)
            times.append((start, end))
        else:
            a, b = interval(patch["usable"], float("inf"))
            require(abs((end-start)-(b-a)) < .001, "Match original shot duration")
            files.append(patch["file"])
            times.append((a, b))
        start = end
    dest = Path(output).resolve()
    require(dest.suffix == ".mp4" and not dest.exists(), "Choose a new MP4")
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "patched.mp4"
        conform(files, times, stage)
        stage.rename(dest)
    return identify(dest)
