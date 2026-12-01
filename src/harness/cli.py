"""Command-line entry point."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from harness import __version__, trace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harness",
        description="Gates that keep AI coding agents inside a spec-driven workflow.",
    )
    parser.add_argument("--version", action="version", version=f"harness {__version__}")
    commands = parser.add_subparsers(dest="command")
    trace_p = commands.add_parser("trace", help="spec_trace gate: specs, trace.lock")
    actions = trace_p.add_subparsers(dest="action", required=True)

    check_p = actions.add_parser("check", help="check specs against trace.lock")
    modes = check_p.add_mutually_exclusive_group()
    modes.add_argument("--main", dest="mode", action="store_const", const="main", default="branch")
    modes.add_argument("--strict", dest="mode", action="store_const", const="strict")

    accept_p = actions.add_parser("accept", help="accept a change's scenarios (human only)")
    accept_p.add_argument("change_id")
    for sub in (check_p, accept_p):
        sub.add_argument("--root", type=Path, help="repository root (default: cwd)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "trace":
        parser.print_help()
        return 0
    root = (args.root or Path.cwd()).absolute()
    if args.action == "accept":
        return trace.accept(
            root, args.change_id, stdin_isatty=sys.stdin.isatty(), env=os.environ, input_fn=input
        )
    try:
        result = trace.check(root, args.mode)
    except trace.UsageError as exc:
        print(f"harness: error: {exc}", file=sys.stderr)
        return 2
    print("\n".join(result.lines()))
    return result.code
