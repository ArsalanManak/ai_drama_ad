"""Production CLI. Supabase operations require --cloud."""
import argparse
import json
import sys
import subprocess
import sqlite3

from . import tools

from .memory import journal, recall, record
from .plan import plan
from .prompt import compile_prompt
from .routing import index, read_json, topic


def main():
    cli = argparse.ArgumentParser(prog="python -m drama")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("routes", help="List topic keys")
    commands.add_parser("guide", help="Retrieve a single topic").add_argument("key")
    for name in ("plan", "prompt"):
        parser = commands.add_parser(name)
        parser.add_argument("project")
        if name == "prompt":
            parser.add_argument("card")
        parser.add_argument("--state", help="Private JSON checkpoint")
    add = commands.add_parser("record", help="Append one private experience")
    add.add_argument("owner")
    add.add_argument("entry")
    find = commands.add_parser("recall", help="Retrieve up to five scoped experiences")
    for field in ("owner", "project", "model", "problem"):
        find.add_argument(field)
    tools.register(commands)
    args = cli.parse_args()
    try:
        if args.command == "routes":
            print(*index(), sep="\n")
        elif args.command == "guide":
            print(topic(args.key))
        elif args.command == "record":
            print(json.dumps(record(journal(args.owner), read_json(args.entry))))
        elif args.command == "recall":
            print(json.dumps(recall(journal(args.owner), args.project, args.model, args.problem),
                             ensure_ascii=False, indent=2))
        elif args.command not in ("plan", "prompt"):
            print(json.dumps(tools.execute(args), ensure_ascii=False, indent=2, allow_nan=False))
        else:
            project = read_json(args.project)
            state = read_json(args.state) if args.state else {}
            if args.command == "plan":
                result = plan(project, state)
            else:
                result = compile_prompt(project, state, read_json(args.card))
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (sqlite3.Error, subprocess.SubprocessError, RuntimeError, ValueError, KeyError, OSError, TypeError, AttributeError) as exc:
        print(f"Check input: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
