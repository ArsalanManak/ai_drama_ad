"""Measure local renders. Heuristic findings always require inspection."""
import difflib
import json
from pathlib import Path
import re
import subprocess

from .plan import number, require, string
from .prompt import spoken_text


def run(*cmd, timeout=180):
    completed = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    require(completed.returncode == 0, f"{cmd[0]} could not read media or write output")
    return completed


def tokens(text):
    return re.findall(r"\w+(?:'\w+)*", text.casefold().replace("’", "'"))


def compare(lines, words, duration):
    require(isinstance(words, list), "Expected word-timed transcript array")
    heard = []
    previous = 0
    for item in words:
        start = number(item["start"], "word start")
        end = number(item["end"], "word end")
        require(0 <= previous <= start < end <= duration + .05, "Invalid word times")
        previous = start
        heard.extend(tokens(string(item["word"], "word")))
    variants = [tokens(" ".join(line[key] for line in lines)) for key in ("text", "spoken")]
    expected = max(variants, key=lambda v: difflib.SequenceMatcher(None, v, heard, autojunk=False).ratio())
    diff = difflib.SequenceMatcher(None, expected, heard, autojunk=False)
    edits = [{"operation": op, "expected": expected[i:j], "heard": heard[a:b]}
             for op, i, j, a, b in diff.get_opcodes() if op != "equal"]
    return {"differences": edits, "head_s": round(words[0]["start"], 4) if words else None,
            "tail_s": round(duration - max(w["end"] for w in words), 4) if words else None}


def evaluate(project, card, video, words=None, sheet=None):
    file = Path(video).resolve(strict=True)
    require(file.is_file(), "Use a local media file")
    clip = next((c for c in project["clips"] if c["id"] == card["clip"]), None)
    require(clip, "Unknown clip")
    script = {line["id"]: line for line in project["script"]}
    lines = [dict(script[i], spoken=spoken_text(script[i])) for i in clip["lines"]]
    media = json.loads(run("ffprobe", "-v", "error", "-protocol_whitelist", "file",
                           "-show_streams", "-show_format", "-of", "json", str(file)).stdout)
    streams = media["streams"]
    v = next((s for s in streams if s["codec_type"] == "video" and
              not s.get("disposition", {}).get("attached_pic")), None)
    require(v, "No video stream")
    duration = float(v.get("duration") or media["format"]["duration"])
    require(duration > 0, "Empty stream")
    audio = any(s["codec_type"] == "audio" for s in streams)
    findings = []
    if abs(duration - number(card["seconds"], "seconds")) > .10:
        findings.append("duration-mismatch")
    width, height = v["width"], v["height"]
    rotation = next((s["rotation"] for s in v.get("side_data_list", []) if "rotation" in s), 0)
    w, h = map(float, project["aspect"].split(":"))
    require(w > 0 and h > 0, "Invalid aspect")
    ratio = width/height
    if v.get("display_aspect_ratio") not in (None, "0:1", "N/A"):
        x, y = map(float, v["display_aspect_ratio"].split(":"))
        ratio = x/y
    if rotation % 180:
        ratio = 1/ratio
    if abs(ratio/(w/h)-1) > .01:
        findings.append("aspect-mismatch")
    base = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-protocol_whitelist",
            "file", "-i", str(file), "-map", f"0:{v['index']}"]
    cmd = base + ["-vf", "scale=320:-2,scdet=t=10,blackdetect=d=0.3,freezedetect=n=-50dB:d=0.75"]
    if audio:
        cmd += ["-map", "0:a:0", "-af", "volumedetect"]
    else:
        findings.append("missing-audio")
    log = run(*cmd, "-f", "null", "-").stderr
    def times(pattern):
        return [float(x) for x in re.findall(pattern + r"\s*([\d.]+)", log)]
    cuts = times("lavfi.scd.time:")
    freezes = times("lavfi.freezedetect.freeze_start:")
    black = times("black_start:")
    if freezes:
        findings.append("inspect-static-intervals")
    if black:
        findings.append("inspect-black-frames")
    planned = [s["end"] for s in card["shots"][:-1]]
    if len(planned) != len(cuts) or any(abs(a-b) > .25 for a,b in zip(planned,cuts)):
        findings.append("inspect-shot-boundaries")
    peak = re.search(r"max_volume: ([-.\d]+) dB", log)
    db = float(peak[1]) if peak else None
    if audio and (db is None or db < -60):
        findings.append("inspect-quiet-audio")
    transcript = None
    if words is None:
        findings.append("transcript-unchecked")
    else:
        transcript = compare(lines, words, duration)
        if transcript["differences"]:
            findings.append("check-words-by-ear")
        if words:
            if transcript["head_s"] < 1 or transcript["tail_s"] < 1:
                findings.append("speech-margin")
            elif transcript["tail_s"] < 1.5:
                findings.append("short-of-preferred-tail")
    if sheet:
        dest = Path(sheet)
        require(dest.suffix.lower() == ".jpg" and not dest.exists(), "Choose a new JPEG path")
        run(*base, "-an", "-vf", f"fps=12/{duration},scale=200:-2,tile=4x3",
            "-frames:v", "1", "-n", str(dest.resolve()))
        require(dest.is_file(), "Could not make contact sheet")
    return {"clip": card["clip"], "duration_s": duration, "encoded_size": [width,height],
            "rotation": rotation, "audio_peak_dbfs": db, "planned_cuts_s": planned,
            "detected_cuts_s": cuts, "static_starts_s": freezes, "black_starts_s": black,
            "transcript": transcript, "findings": findings, "producer_approval": "unknown",
            "manual_checks": ["face and wardrobe", "hands, packaging and scale", "light and color",
                              "voice, pronunciation and lip sync", "motion and continuity"]}


def transcribe(video, model_dir):
    """Use a local CTranslate2 Whisper model. Never fetch weights here."""
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise ValueError("Install faster-whisper and supply a local model directory") from exc
    require(Path(model_dir).is_dir(), "Expected a local Whisper model directory")
    model = WhisperModel(str(Path(model_dir).resolve()), device="cpu", compute_type="int8",
                         local_files_only=True)
    # Use the same audio stream and file-only input policy as evaluate().
    source = Path(video).resolve(strict=True)
    require(source.is_file(), "Use a local media file")
    audio = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file",
                            "-i", str(source), "-map", "0:a:0", "-ar", "16000", "-ac", "1",
                            "-f", "f32le", "-"], capture_output=True, timeout=180, check=True)
    samples = np.frombuffer(audio.stdout, dtype="<f4").copy()
    segments, _ = model.transcribe(samples, word_timestamps=True)
    return [{"word": w.word.strip(), "start": float(w.start), "end": float(w.end)}
            for segment in segments for w in segment.words if w.word.strip()]


def sample_frame(path, second):
    """Compare small RGB samples of two stills or two corresponding video frames."""
    source = Path(path).resolve(strict=True)
    require(source.is_file() and number(second, "frame second") >= 0, "Expected local frame")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file",
           "-i", str(source), "-ss", str(second), "-frames:v", "1", "-vf", "scale=64:64",
           "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    frame = subprocess.run(cmd, capture_output=True, timeout=180, check=True).stdout
    require(len(frame) == 64*64*3, "Frame outside media")
    return frame


def compare_frames(first, second, start=0, end=0):
    a, b = sample_frame(first, start), sample_frame(second, end)
    def mean(frame):
        return [round(sum(frame[i::3])/4096, 2) for i in range(3)]
    before, after = mean(a), mean(b)
    return {"before_rgb": before, "after_rgb": after,
            "shift_rgb": [round(y-x, 2) for x, y in zip(before, after)],
            "mean_absolute_difference": round(sum(abs(x-y) for x, y in zip(a, b))/len(a), 3),
            "manual": "Check framing, skin, identity, wardrobe, product scale and light by eye."}
