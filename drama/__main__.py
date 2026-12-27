"""Local files and production tools."""
import argparse
import json
import sys
import subprocess

from . import tools

from .plan import plan
from .prompt import compile_prompt
from .routing import guide, index, read_json, source


def main():
    cli = argparse.ArgumentParser(prog="python -m drama")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("routes", help="List topic keys")
    reader = commands.add_parser("guide", help="Read a guide and its full supporting pages")
    reader.add_argument("key")
    reader.add_argument("--brief", action="store_true", help="Skip attached source pages")
    pages = commands.add_parser("source", help="Read pages of a private PDF with pdftotext")
    pages.add_argument("code")
    pages.add_argument("first", type=int)
    pages.add_argument("last", type=int, nargs="?")
    for name in ("plan", "prompt"):
        parser = commands.add_parser(name)
        parser.add_argument("project")
        if name == "prompt":
            parser.add_argument("card")
        parser.add_argument("--state", help="Private JSON checkpoint")
    tools.register(commands)
    args = cli.parse_args()
    try:
        if args.command == "routes":
            print(*index(), sep="\n")
        elif args.command == "source":
            print(source(args.code, args.first, args.last))
        elif args.command == "guide":
            print(guide(args.key, args.brief))
        elif args.command not in ("plan", "prompt"):
            print(json.dumps(tools.execute(args), ensure_ascii=False,
                             indent=2, allow_nan=False))
        else:
            project = read_json(args.project)
            state = read_json(args.state) if args.state else {}
            if args.command == "plan":
                result = plan(project, state)
            else:
                result = compile_prompt(project, state, read_json(args.card))
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (subprocess.SubprocessError, RuntimeError, ValueError, KeyError, OSError, TypeError, AttributeError) as exc:
        print(f"Check input: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
