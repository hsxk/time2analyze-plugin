#!/usr/bin/env python3
"""Sync or verify `directory-plugin/` against the repository root.

Usage:
    python3 .github/scripts/sync_directory_plugin.py --write   # sync root -> directory-plugin/
    python3 .github/scripts/sync_directory_plugin.py --check   # fail if out of sync (for CI)
"""

from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DP = ROOT / "directory-plugin"

DECK_OLD = (
    "   - Prefer the bundled deterministic renderer `scripts/render_deck.py` "
    "(`python3 scripts/render_deck.py <deck_data.json> <output.pptx> --lang ja|en|zh`, requires `python-pptx`) "
    "for instant, overlap-free institutional slides, or adapt it when the user asks for custom slides, themes, or `pptxgenjs` output."
)
DECK_NEW = (
    "   - Write and run a clean `python-pptx` (or `pptxgenjs`) script following `references/deck-layout-spec.md` "
    "to generate an overlap-free 16:9 institutional `.pptx` deck with native editable charts and tables."
)

EXCEL_OLD = (
    "   - Prefer the bundled deterministic renderer `scripts/render_valuation_xlsx.py` "
    "(`python3 scripts/render_valuation_xlsx.py <model_pack.json> <output.xlsx>`, requires `openpyxl`) "
    "to produce the complete 9-sheet live-formula workbook cleanly, then apply any user-supplied analyst overrides "
    "(`terminal_growth`, `tax_rate`, or JP share prices) directly into the unlocked input cells."
)
EXCEL_NEW = (
    "   - Write and run a clean `openpyxl` script following `references/excel-model-spec.md` "
    "to produce the complete 9-sheet live-formula `.xlsx` workbook cleanly, populating any user-supplied analyst overrides "
    "(`terminal_growth`, `tax_rate`, or JP share prices) in the unlocked input cells."
)


def expected_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    files[".claude-plugin/plugin.json"] = (ROOT / ".claude-plugin" / "plugin.json").read_bytes()
    files[".mcp.json"] = (ROOT / ".mcp.json").read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = readme.replace("+ bundled `render_deck.py` ", "").replace("+ `render_valuation_xlsx.py`", "")
    files["README.md"] = readme.encode("utf-8")

    for skill_dir in sorted((ROOT / "skills").iterdir()):
        if not skill_dir.is_dir():
            continue
        for src in sorted(skill_dir.rglob("*")):
            if not src.is_file():
                continue
            rel = src.relative_to(ROOT)
            # Exclude scripts/ and any non-allowlisted file types
            if "scripts" in rel.parts or src.suffix.lower() in {".py", ".sh", ".svg"}:
                continue
            data = src.read_bytes()
            if rel.as_posix() == "skills/company-deck-builder/SKILL.md":
                text = data.decode("utf-8").replace(DECK_OLD, DECK_NEW)
                data = text.encode("utf-8")
            elif rel.as_posix() == "skills/financial-model-excel-builder/SKILL.md":
                text = data.decode("utf-8").replace(EXCEL_OLD, EXCEL_NEW)
                data = text.encode("utf-8")
            files[rel.as_posix()] = data

    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync or check directory-plugin/ parity.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="Write synced files into directory-plugin/")
    mode.add_argument("--check", action="store_true", help="Verify directory-plugin/ is in sync")
    args = parser.parse_args(argv)

    want = expected_files()
    # Preserve .claude-plugin/icon.png (binary raster asset managed separately)
    preserved = {".claude-plugin/icon.png"}

    if args.write:
        for rel, content in want.items():
            dst = DP / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(content)
        # Remove stale files not in want or preserved
        for existing in sorted(DP.rglob("*")):
            if existing.is_file():
                rel = existing.relative_to(DP).as_posix()
                if rel not in want and rel not in preserved:
                    existing.unlink()
        print(f"OK: synced {len(want)} files into directory-plugin/")
        return 0

    diffs: list[str] = []
    for rel, content in want.items():
        dst = DP / rel
        if not dst.exists():
            diffs.append(f"MISSING: directory-plugin/{rel}")
        elif dst.read_bytes() != content:
            diffs.append(f"DRIFT: directory-plugin/{rel}")

    for existing in sorted(DP.rglob("*")):
        if existing.is_file():
            rel = existing.relative_to(DP).as_posix()
            if rel not in want and rel not in preserved:
                diffs.append(f"EXTRA: directory-plugin/{rel}")

    if diffs:
        print("\n".join(diffs))
        print("\nRun: python3 .github/scripts/sync_directory_plugin.py --write")
        return 1

    print(f"OK: directory-plugin/ in sync ({len(want)} tracked files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
