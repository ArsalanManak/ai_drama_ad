"""Local planning, review and production commands."""
import shutil

from . import checkpoint, delivery, media, production
from .routing import ROOT, index, read_json, topic


def register(commands):
    commands.add_parser("doctor", help="Check guides and media tools")
    compare = commands.add_parser("compare-frames", help="Measure visual differences at two timestamps")
    compare.add_argument("first")
    compare.add_argument("second")
    compare.add_argument("--start", type=float, default=0)
    compare.add_argument("--end", type=float, default=0)
    for name, keys, help_text in (
        ("event", ["entry"], "Apply one managed production event"),
        ("status", [], "Show clip dependencies, jobs and spend"),
        ("deliver", ["edit", "folder"], "Assemble a review cut and captions"),
        ("splice", ["request", "replacements", "output"], "Replace failed shots"),
        ("save", ["project", "state"], "Append a standalone JSON checkpoint"),
        ("restore", [], "Read a saved JSON checkpoint"),
    ):
        cmd = commands.add_parser(name, help=help_text)
        for key in ["owner", "project_id", *keys]:
            cmd.add_argument(key)
        if name in ("event", "save", "restore"):
            cmd.add_argument("--revision", type=int, required=name != "restore")
        if name == "status":
            cmd.add_argument("--audit", action="store_true")
    review = commands.add_parser("evaluate", help="Inspect one local clip with FFmpeg")
    for key in ("project", "card", "video"):
        review.add_argument(key)
    speech = review.add_mutually_exclusive_group()
    speech.add_argument("--words", help="Word timing JSON")
    speech.add_argument("--whisper", help="Local faster-whisper model directory")
    review.add_argument("--sheet", help="Write a new JPEG contact sheet")


def execute(args):
    task = args.command
    if task == "doctor":
        routes = list(index())
        for key in routes:
            if not topic(key).strip():
                raise ValueError(f"Empty guide {key}")
        return {"routes": len(routes), "media": {cmd: bool(shutil.which(cmd))
                for cmd in ("ffmpeg", "ffprobe")}}
    if task == "compare-frames":
        return media.compare_frames(args.first, args.second, args.start, args.end)
    if task == "evaluate":
        words = read_json(args.words) if args.words else None
        if args.whisper:
            words = media.transcribe(args.video, args.whisper)
        return media.evaluate(read_json(args.project), read_json(args.card),
                              args.video, words, args.sheet)
    path = checkpoint.profile(ROOT / "private", args.owner)
    project = args.project_id
    if task == "event":
        return production.advance(path, project, args.revision, read_json(args.entry))
    if task == "save":
        payload = checkpoint.snapshot(read_json(args.project), read_json(args.state))
        return checkpoint.save(path, project, payload, args.revision)
    if task == "restore":
        return checkpoint.restore(path, project, args.revision)
    row = production.load(path, project)
    if task == "status":
        return production.status(row, audit=args.audit)
    if task == "deliver":
        return delivery.deliver(row, read_json(args.edit), args.folder)
    if task == "splice":
        return delivery.splice(row, args.request, read_json(args.replacements), args.output)
    raise ValueError("Unknown command")
