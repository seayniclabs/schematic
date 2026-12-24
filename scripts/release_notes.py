#!/usr/bin/env python3
"""Print the release notes for a tag, or fail if the release is not consistent.

The tag must be `v` + the version in .claude-plugin/plugin.json, and CHANGELOG.md
must have a non-empty "## X.Y.Z — date" section for that version.
Usage: python scripts/release_notes.py v1.2.3   (exit 0 = notes on stdout)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def notes(tag: str, version: str, changelog: str) -> str:
    if tag != f"v{version}":
        raise ValueError(f"tag {tag!r} does not match plugin.json version {version!r}")
    m = re.search(rf"^## {re.escape(version)}(?=[ \t]|$)[^\n]*\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    if not m or not m.group(1).strip():
        raise ValueError(f"CHANGELOG.md has no section, or an empty one, for {version}")
    return m.group(1).strip() + "\n"


def main(argv: list[str], root: Path = ROOT) -> int:
    if len(argv) != 1:
        print("usage: release_notes.py <tag>", file=sys.stderr)
        return 2
    try:
        version = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        text = notes(argv[0], version, (root / "CHANGELOG.md").read_text(encoding="utf-8"))
    except (OSError, KeyError, ValueError) as e:
        print(f"release_notes: {e}", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
