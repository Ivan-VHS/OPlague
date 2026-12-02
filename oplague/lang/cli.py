"""Command-line interface for OPL source validation and read-only execution."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .diagnostics import OplDiagnostic
from .runtime import compile_file, execute, run_file, write_report_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m oplague.lang",
        description="Validate or run OPL read-only driver and configuration inspections.",
    )
    commands = parser.add_subparsers(dest="command")
    check = commands.add_parser("check", help="parse, type-check and lower source without opening artifacts")
    check.add_argument("program", type=Path, help="OPL source file")
    run = commands.add_parser("run", help="run bounded read-only artifact inspections")
    run.add_argument("program", type=Path, help="OPL source file")
    run.add_argument("--output", type=Path, help="write the JSON report to this explicit path")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0

    try:
        if args.command == "check":
            _, program = compile_file(args.program)
            print(f"OPL VALID v{program.version} | {len(program.instructions)} instruction(s)")
            return 0

        if args.command == "run":
            source_path, program = compile_file(args.program)
            report = execute(program, source_path)
            if args.output is not None:
                destination = write_report_file(args.output, report, source_path, program)
                print(f"OPL REPORT WRITTEN | {destination.name}")
            else:
                print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
            return 0

        parser.error("unknown command")
    except OplDiagnostic as error:
        print(str(error), file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(f"OPL-E399: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
