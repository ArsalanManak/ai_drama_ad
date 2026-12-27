"""Additional CLI commands, loaded without importing optional ML runtimes."""
from pathlib import Path

from . import checkpoint, context, learning, local, media, memory, retrieval
from . import delivery, insights, production
from .memory import journal
from .routing import read_json


def register(commands):
    commands.add_parser("doctor", help="Check routes and media tools")
    compare = commands.add_parser("compare-frames", help="Measure visual differences at two timestamps")
    compare.add_argument("first")
    compare.add_argument("second")
    compare.add_argument("--start", type=float, default=0)
    compare.add_argument("--end", type=float, default=0)
    for name, keys in (
        ("event", ["entry"]), ("status", []), ("deliver", ["edit", "folder"]),
        ("splice", ["request", "replacements", "output"]),
        ("reflect", ["model", "problem"]), ("benchmark", ["model"]),
        ("replay", ["model", "cases"]), ("propose", ["model", "lesson", "cases"]),
    ):
        cmd = commands.add_parser(name)
        for key in ["owner", "project_id", *keys]:
            cmd.add_argument(key)
        if name == "event":
            cmd.add_argument("--revision", type=int, required=True)
        if name == "status":
            cmd.add_argument("--audit", action="store_true")
        if "cases" in keys:
            cmd.add_argument("--vectors", action="store_true")
    admin = commands.add_parser("local", help="Manage the local PostgreSQL installation")
    admin.add_argument("action", choices=["up", "status", "stop", "backup", "recover"])
    admin.add_argument("filename", nargs="?")
    migrate = commands.add_parser("import-files", help="Import a profile into empty PostgreSQL storage")
    migrate.add_argument("owner")
    pref = commands.add_parser("preference", help="Log a producer preference or withdrawal")
    pref.add_argument("owner")
    pref.add_argument("entry")
    graph = commands.add_parser("graph", help="Show immediate dependencies and consumers")
    for key in ("owner", "project_id", "clip"):
        graph.add_argument(key)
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
        ("context", "Build bounded local context for one task"),
        ("search", "Find guides, evidence and reviewed lessons"),
        ("reindex", "Refresh a scoped PostgreSQL search index"),
        ("learn", "Show evidence and counterexamples for a problem"),
        ("metrics", "Summarize recorded approvals and costs"),
        ("save", "Append a versioned production checkpoint"),
        ("restore", "Read a checkpoint without modifying it"),
    ):
        p = commands.add_parser(command, help=help_text)
        p.add_argument("owner")
        p.add_argument("project_id")
        if command in ("context", "search", "reindex", "learn", "metrics"):
            p.add_argument("model")
        if command in ("context", "search", "reindex"):
            p.add_argument("--vectors", action="store_true", help="Use local BGE embeddings")
        if command in ("save", "restore", "reindex", "search"):
            p.add_argument("--cloud", action="store_true",
                           help="Explicitly use an authenticated Supabase project")
        if command == "context":
            p.add_argument("query")
            p.add_argument("--clip")
            p.add_argument("--budget", type=int, default=3200)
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
    if task == "doctor":
        return insights.doctor()
    if task == "compare-frames":
        return media.compare_frames(args.first, args.second, args.start, args.end)
    if task == "evaluate":
        words = read_json(args.words) if args.words else None
        if args.whisper:
            words = media.transcribe(args.video, args.whisper)
        return media.evaluate(read_json(args.project), read_json(args.card),
                              args.video, words, args.sheet)
    if task == "local":
        return local.manage(args.action, args.filename)
    with local.store(args.owner, postgres=task in ("context", "import-files", "graph", "preference")) as path:
        return dispatch(args, path)


def dispatch(args, path):
    task = args.command
    if task == "import-files":
        return path.import_files(journal(args.owner))
    if task == "record":
        return memory.record(path, production.link_experience(path, read_json(args.entry)))
    if task == "recall":
        return memory.recall(path, args.project, args.model, args.problem)
    if task == "graph":
        return path.graph(args.project_id, args.clip)
    if task == "preference":
        return path.set_preference(read_json(args.entry))
    if task == "decide":
        return learning.decide(path, read_json(args.entry))
    project = args.project_id
    if task == "event":
        return production.advance(path, project, args.revision, read_json(args.entry))
    if task in ("status", "deliver", "splice"):
        row = production.load(path, project)
        if task == "status":
            return production.status(row, audit=args.audit)
        if task == "deliver":
            return delivery.deliver(row, read_json(args.edit), args.folder)
        return delivery.splice(row, args.request, read_json(args.replacements), args.output)
    if task == "reflect":
        return insights.reflect(path, project, args.model, args.problem)
    if task == "benchmark":
        return insights.benchmark(path, project, args.model)
    if task == "replay":
        return insights.replay(path, project, args.model, read_json(args.cases), args.vectors)
    if task == "propose":
        return insights.proposal(path, project, args.model, args.lesson, read_json(args.cases), args.vectors)
    if task == "context":
        return context.pack(path, project, args.model, args.query, args.clip, args.budget, args.vectors)
    if task == "learn":
        return learning.candidates(path, project, args.model, args.problem)
    if task == "metrics":
        return learning.metrics(path, project, args.model)
    if task == "search":
        return retrieval.search(path, project, args.model, args.query,
                                args.vectors, args.cloud, args.limit)
    if task == "reindex":
        if not args.cloud:
            if isinstance(path, Path):
                raise ValueError("Start local PostgreSQL before reindexing")
            engine = retrieval.encoder() if args.vectors else None
            return path.refresh(project, args.model, engine, force=True)
        docs = [d for d in retrieval.documents(path, project, args.model) if d["kind"] != "preference"]
        if args.vectors:
            retrieval.embed(docs, retrieval.encoder())
        return retrieval.rpc("reindex", dict(p_project=project, p_model=args.model, p_docs=docs))
    db = path.with_name("runs.sqlite") if isinstance(path, Path) else None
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
        if db is None:
            return path.save(project, payload, args.revision)
        return checkpoint.save(db, project, payload, args.revision)
    if task == "restore":
        if args.cloud:
            return retrieval.rpc("restore", dict(p_project=project, p_revision=args.revision))
        if db is None:
            return path.restore(project, args.revision)
        return checkpoint.restore(db, project, args.revision)
    raise ValueError("Unknown command")
