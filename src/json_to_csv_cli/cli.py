"""Command-line entry point for json-to-csv-cli."""
from __future__ import annotations

import argparse
import json
import sys

from .core import csv_to_json, json_to_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="json-to-csv-cli",
        description="Convert a JSON array of flat objects to CSV, and back again.",
    )
    parser.add_argument(
        "file", nargs="?", default=None, help="Input file to read (default: stdin)"
    )
    parser.add_argument(
        "--reverse", action="store_true", help="Convert CSV to a JSON array of objects instead"
    )
    parser.add_argument("--out", default=None, help="Write output to this path (default: stdout)")
    return parser


def _read_input(path: str | None) -> str:
    if path is None:
        return sys.stdin.read()
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def _write_output(text: str, path: str | None) -> None:
    if path is None:
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")
    else:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        source = _read_input(args.file)
    except OSError as exc:
        print(f"json-to-csv-cli: error: could not read input: {exc}", file=sys.stderr)
        return 2

    try:
        if args.reverse:
            data = csv_to_json(source)
            output = json.dumps(data, indent=2)
        else:
            data = json.loads(source)
            if not isinstance(data, list):
                print(
                    "json-to-csv-cli: error: input JSON must be an array of objects",
                    file=sys.stderr,
                )
                return 2
            output = json_to_csv(data)
    except json.JSONDecodeError as exc:
        print(f"json-to-csv-cli: error: invalid JSON input: {exc}", file=sys.stderr)
        return 2

    try:
        _write_output(output, args.out)
    except OSError as exc:
        print(f"json-to-csv-cli: error: could not write output: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
