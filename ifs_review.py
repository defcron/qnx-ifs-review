#!/usr/bin/env python3
"""Compare two default QNX SDP 8.0 dumpifs listings from the build host."""

from __future__ import annotations

import argparse
from codecs import BOM_UTF16_BE, BOM_UTF16_LE
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys


HEADER = re.compile(r"^\s*Offset\s+Size\s+Name\s*$")
ENTRY = re.compile(r"^\s*([0-9a-fA-F]+|----)\s+([0-9a-fA-F]+|----)\s+(.+?)\s*$")
METADATA = re.compile(r"^(?:\*\.boot|startup\.\*|Startup-header|Image-header|Image-directory|Root-dirent)(?:\s|$)")


@dataclass(frozen=True)
class Entry:
    size: int | None
    target: str | None


def read_listing(path: Path) -> dict[str, Entry]:
    entries: dict[str, Entry] = {}
    started = False
    raw_listing = path.read_bytes()
    encoding = "utf-16" if raw_listing.startswith((BOM_UTF16_LE, BOM_UTF16_BE)) else "utf-8-sig"
    for line_number, line in enumerate(raw_listing.decode(encoding).splitlines(), 1):
        if not started:
            started = bool(HEADER.fullmatch(line))
            continue
        if not line.strip() or line.lstrip().startswith("Checksums:"):
            continue
        match = ENTRY.fullmatch(line)
        if match is None:
            raise ValueError(f"{path}:{line_number}: unexpected dumpifs row")
        _, raw_size, description = match.groups()
        if METADATA.match(description):
            continue
        name, _, target = description.partition(" -> ")
        name = name.removeprefix("/")
        if name in entries or not name:
            raise ValueError(f"{path}:{line_number}: duplicate or empty entry: {name!r}")
        size = None if raw_size == "----" else int(raw_size, 16)
        entries[name] = Entry(size, target or None)
    if not started or not entries:
        raise ValueError(f"{path}: expected a dumpifs Offset/Size/Name table with file entries")
    return entries


def compare(before: dict[str, Entry], after: dict[str, Entry], required: list[str]) -> dict:
    common = before.keys() & after.keys()
    return {
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "size_changes": [
            {"path": path, "before_bytes": before[path].size, "after_bytes": after[path].size}
            for path in sorted(common) if before[path].size != after[path].size
        ],
        "link_changes": [
            {"path": path, "before": before[path].target, "after": after[path].target}
            for path in sorted(common) if before[path].target != after[path].target
        ],
        "missing_required": sorted(set(required) - after.keys()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--require", action="append", default=[], metavar="PATH",
                        help="Require a candidate path. Repeat for each path.")
    args = parser.parse_args()
    try:
        report = compare(read_listing(args.baseline), read_listing(args.candidate),
                         [path.removeprefix("/") for path in args.require])
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(bool(report["missing_required"]))


if __name__ == "__main__":
    sys.exit(main())
