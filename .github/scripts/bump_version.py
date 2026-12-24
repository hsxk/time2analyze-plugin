#!/usr/bin/env python3
"""Bump Time2Analyze plugin version across all manifests and CHANGELOG.md.

Usage:
    python3 scripts/bump_version.py --bump minor
    python3 scripts/bump_version.py --version 0.5.0
    python3 scripts/bump_version.py --extract-notes 0.5.0
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
MANIFESTS = (
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "directory-plugin/.claude-plugin/plugin.json",
)


def parse_semver(raw: str) -> tuple[int, int, int]:
    m = SEMVER_RE.fullmatch(raw.strip())
    if not m:
        raise SystemExit(f"ERROR: invalid semver '{raw}' (expected X.Y.Z)")
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def next_version(current: str, bump: str) -> str:
    major, minor, patch = parse_semver(current)
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    if bump == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise SystemExit(f"ERROR: unknown bump '{bump}'")


def update_manifests(version: str) -> None:
    for rel in MANIFESTS:
        path = ROOT / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        data["version"] = version
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def update_changelog(version: str) -> None:
    path = ROOT / "CHANGELOG.md"
    text = path.read_text(encoding="utf-8")
    today = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d")
    header = f"## {version} — {today}"
    if re.search(rf"^## {re.escape(version)}\b", text, re.M):
        return
    if re.search(r"^## Unreleased\b.*$", text, re.M):
        text = re.sub(r"^## Unreleased\b.*$", header, text, count=1, flags=re.M)
    else:
        text = text.replace(
            "# Changelog\n",
            f"# Changelog\n\n{header}\n\n- Maintenance release.\n",
            1,
        )
    path.write_text(text, encoding="utf-8")


def extract_notes(version: str) -> str:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    pattern = rf"^## {re.escape(version)}\b[^\n]*\n(.*?)(?=^## |\Z)"
    m = re.search(pattern, text, re.M | re.S)
    if not m:
        return f"Release v{version} of Time2Analyze Plugin."
    return m.group(1).strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Version bumper & changelog extractor.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--bump", choices=["patch", "minor", "major"])
    group.add_argument("--version", help="Explicit semver (e.g. 0.5.0)")
    group.add_argument("--extract-notes", metavar="VERSION", help="Print changelog notes for VERSION")
    args = parser.parse_args(argv)

    if args.extract_notes:
        print(extract_notes(args.extract_notes.lstrip("v")))
        return 0

    current = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    target = args.version.lstrip("v") if args.version else next_version(current, args.bump)
    parse_semver(target)
    update_manifests(target)
    update_changelog(target)
    print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
