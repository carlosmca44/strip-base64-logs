#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
strip_base64.py

Strips long base64 payloads (embedded images/files) from log files.

Any field in `fieldName=<value>` or JSON `"fieldName": "<value>"` form
whose value is a base64-like string of at least --min-length characters
(default 100) is treated as encoded binary content (images, attachments,
etc.) and its value is replaced by a short literal marker (default:
`<base64 file>`), preserving the field name (cleaned JSON stays valid).

The original file is NEVER modified. The cleaned copy is written next to
it with a `_no_base64` suffix (configurable with --suffix), in the same
directory.

Usage:
    python3 strip_base64.py <file.txt> [other_file.txt ...]
    python3 strip_base64.py --min-length 200 --marker "<b64>" <file.txt>

Exit codes:
    0  all files processed (or --help shown)
    1  at least one file does not exist
"""

import argparse
import re
import sys
from pathlib import Path

DEFAULT_MIN_LENGTH = 100
DEFAULT_MARKER = "<base64 file>"
DEFAULT_SUFFIX = "_no_base64"


def build_pattern(min_length: int) -> re.Pattern:
    """Field name followed by "=" (key=value) or by '": "' (JSON) and a
    base64 value of at least `min_length` characters (includes the
    optional "==" padding). Any field with a value that long is safely
    base64-encoded binary content (images, files, etc.).

    Group 1 keeps the field name and its separator so the replacement can
    preserve them; in JSON, group 1 includes the opening quote, so the
    cleaned value stays quoted and the JSON remains valid. Field names
    may contain letters, digits, "_", "-" and "."."""
    return re.compile(
        (
            rb'([A-Za-z_][A-Za-z0-9_.-]*=|"[A-Za-z_][A-Za-z0-9_.-]*"\s*:\s*"\s*)'
            rb'([A-Za-z0-9+/]{%d,}={0,2})'
        ) % min_length
    )


def process_file(path: Path, pattern: re.Pattern, marker: bytes,
                 suffix: str) -> None:
    data = path.read_bytes()
    # Callable replacement: the marker is inserted as-is, without
    # interpreting backslash sequences.
    cleaned, n = pattern.subn(lambda m: m.group(1) + marker, data)

    out = path.with_name(path.stem + suffix + path.suffix)
    out.write_bytes(cleaned)

    # Verification: no long base64 fragment should remain
    residue = pattern.search(cleaned)

    print(f"Input        : {path}")
    print(f"Output       : {out}")
    print(f"Replacements : {n} base64 blob(s) -> {marker.decode(errors='replace')}")
    print(f"Sizes        : {len(data):,} -> {len(cleaned):,} bytes")
    print(f"Lines        : {data.count(10):,} -> {cleaned.count(10):,}")
    if residue is None:
        print("Verification : OK (no long base64 content left)")
    else:
        print("Verification : WARNING, long base64 content remains in output")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="strip_base64.py",
        description=(
            "Replace long base64 payloads in log files with a short "
            "marker. The original files are never modified; the cleaned "
            "copy of each file is written next to it with a suffix "
            "(default: '_no_base64')."
        ),
        epilog=(
            "examples:\n"
            "  python3 strip_base64.py app_logs.txt\n"
            "  python3 strip_base64.py logs/*.txt --min-length 200\n"
            "  python3 strip_base64.py app_logs.txt --marker '<b64>'"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "files", nargs="+", metavar="FILE",
        help="log file(s) to clean",
    )
    parser.add_argument(
        "--min-length", type=int, default=DEFAULT_MIN_LENGTH, metavar="N",
        help=f"minimum base64 value length to strip (default: {DEFAULT_MIN_LENGTH})",
    )
    parser.add_argument(
        "--marker", default=DEFAULT_MARKER, metavar="TEXT",
        help=f"text that replaces each base64 value (default: {DEFAULT_MARKER})",
    )
    parser.add_argument(
        "--suffix", default=DEFAULT_SUFFIX, metavar="SUFFIX",
        help=(
            "suffix appended to the file name for the cleaned copy "
            f"(default: {DEFAULT_SUFFIX})"
        ),
    )
    args = parser.parse_args(argv)

    if args.min_length < 1:
        print("ERROR: --min-length must be at least 1")
        return 1

    pattern = build_pattern(args.min_length)
    marker = args.marker.encode("utf-8")

    rc = 0
    for arg in args.files:
        p = Path(arg)
        if not p.is_file():
            print(f"ERROR: file '{arg}' does not exist\n")
            rc = 1
            continue
        process_file(p, pattern, marker, args.suffix)
        print()
    return rc


if __name__ == "__main__":
    sys.exit(main())
