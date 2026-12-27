"""Additional CLI commands, loaded without importing optional ML runtimes."""
from . import checkpoint, learning, media, retrieval
from .memory import journal
from .routing import read_json


def register(commands):
    review = commands.add_parser("evaluate", help="Inspect one local clip with FFmpeg")
    for key in ("project", "card", "video"):
        review.add_argument(key)
    speech = review.add_mutually_exclusive_group()
    speech.add_argument("--words", help="Word timing JSON")
    speech.add_argument("--whisper", help="Local faster-whisper model directory")
    review.add_argument("--sheet", help="Write a new JPEG contact sheet")
    decision = commands.add_parser("decide", help="Log a private producer lesson decision")
    decision.add_argument("owner")
    decision.add_argument("entry")
    for command, help_text in (
        ("search", "Find guides, evidence and reviewed lessons"),
        ("reindex", "Explicitly replace one private Supabase search index"),
        ("learn", "Show evidence and counterexamples for a problem"),
        ("metrics", "Summarize recorded approvals and costs"),
        ("save", "Append a versioned production checkpoint"),
        ("restore", "Read a checkpoint without modifying it"),
    ):
        p = commands.add_parser(command, help=help_text)
        p.add_argument("owner")
        p.add_argument("project_id")
        if command in ("search", "reindex", "learn", "metrics"):
            p.add_argument("model")
        if command in ("search", "reindex"):
            p.add_argument("--vectors", action="store_true", help="Use local BGE embeddings")
        if command in ("save", "restore", "reindex", "search"):
            p.add_argument("--cloud", action="store_true", required=command == "reindex",
                           help="Explicitly use an authenticated Supabase project")
        if command == "search":
            p.add_argument("query")
            p.add_argument("--limit", type=int, default=5)
        if command == "learn":
            p.add_argument("problem")
        if command == "save":
            p.add_argument("project")
            p.add_argument("state")
        if command in ("save", "restore"):
            p.add_argument("--revision", type=int, required=command == "save")


def execute(args):
    task = args.command
    if task == "evaluate":
        words = read_json(args.words) if args.words else None
        if args.whisper:
            words = media.transcribe(args.video, args.whisper)
        return media.evaluate(read_json(args.project), read_json(args.card),
                              args.video, words, args.sheet)
    path = journal(args.owner)
    if task == "decide":
        return learning.decide(path, read_json(args.entry))
    project = args.project_id
    if task == "learn":
        return learning.candidates(path, project, args.model, args.problem)
    if task == "metrics":
        return learning.metrics(path, project, args.model)
    if task == "search":
        return retrieval.search(path, project, args.model, args.query,
                                args.vectors, args.cloud, args.limit)
    if task == "reindex":
        docs = list(retrieval.documents(path, project, args.model))
        if args.vectors:
            retrieval.embed(docs, retrieval.encoder())
        return retrieval.rpc("reindex", dict(p_project=project, p_model=args.model, p_docs=docs))
    db = path.with_name("runs.sqlite")
    if task == "save":
        payload = checkpoint.snapshot(read_json(args.project), read_json(args.state))
        if args.cloud:
            if args.revision > 1:
                previous = retrieval.rpc("restore", dict(p_project=project,
                                                         p_revision=args.revision - 1))
                if not previous:
                    raise ValueError("Stale checkpoint revision")
                checkpoint.transition(previous["payload"], payload)
            return retrieval.rpc("checkpoint", dict(p_project=project, p_revision=args.revision,
                                                    p_payload=payload))
        return checkpoint.save(db, project, payload, args.revision)
    if task == "restore":
        if args.cloud:
            return retrieval.rpc("restore", dict(p_project=project, p_revision=args.revision))
        return checkpoint.restore(db, project, args.revision)
    raise ValueError("Unknown command")
