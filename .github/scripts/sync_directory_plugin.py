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


DIRECTORY_README = """# Time2Analyze

**English** — Pull **Japanese EDINET** and **US SEC EDGAR** statutory filings directly into Claude — then turn them into editable `.pptx` company decks, live-formula `.xlsx` DCF/Comps models, or source-cited Japan M&A, accounting, and governance reviews.

**日本語** — 日本の **EDINET**（有価証券報告書等）および米国の **SEC EDGAR** の法定開示データを Claude に直接取り込み、編集可能な `.pptx` 企業概要資料、数式付き `.xlsx` DCF/マルチプル評価モデル、出典付きの日本 M&A・会計基準・ガバナンス分析を作成できます。

**中文** — 将日本 **EDINET**（有价证券报告书等）与美国 **SEC EDGAR** 官方披露数据直接接入 Claude，快速生成可编辑的 `.pptx` 公司概览演示文稿、带动态公式的 `.xlsx` DCF/可比公司估值模型，以及附带原始公告引用的日本 M&A、会计准则与公司治理分析。

## Authentication
Sign in with your Time2Analyze account via OAuth 2.1 when connecting the remote MCP server, or use a `dsmcp_*` API key from [time2analyze.com/mcp](https://time2analyze.com/mcp).

## What You Get

### 1. Remote Disclosure MCP (`time2analyze-edinet`)
47 active read-only tools across Japan EDINET and US SEC:
- **Deliverable packs**: `get_company_deck_data` (PPTX data pack), `get_valuation_model_pack` (DCF / WACC / Bridge / Comps pack)
- **Fundamentals & segments**: multi-period financials, screening, cross-market peer comparison, unified `get_company_segments`, `>=10%` customers
- **Filings, ownership & market inputs**: 10-K/20-F/10-Q narratives, Form 4 / 13D / 5%-rule holdings, TOB/buybacks, restatement diffs, JGB/UST yield curves, Damodaran ERP/betas, FX, funds, and raw XBRL
- Every figure is **latest-corrected** with `stable_url` filing citations and explicit `quality_flags` (missing inputs stay `null`, never `0`).

### 2. Nine Specialist & Deliverable Skills

**Deliverable Builders (JP EDINET + US SEC)**
| Skill | Output |
|---|---|
| **`company-deck-builder`** | Editable 16:9 `.pptx` company overview deck via `get_company_deck_data` (native charts, sources & omissions slide). |
| **`financial-model-excel-builder`** | 9-sheet live-formula `.xlsx` (`Assumptions`, `Historical`, `WACC`, `DCF`, `Bridge`, `Sensitivity`, `PeerComps`, `Checks`, `Sources`) via `get_valuation_model_pack`. |

**Japan Domain Skills (EDINET)**
| Skill | Focus |
|---|---|
| **`jp-fdd-qoe-bridge`** | M&A FDD: QoE, after-tax Net Debt / Debt-like items, NWC, EV-to-Equity bridge. |
| **`jp-accounting-standards-comparator`** | J-GAAP vs IFRS / US-GAAP adjustments (goodwill, ASBJ No. 34 leases, IFRS 18, OCI, cash flows). |
| **`jp-governance-tob-ownership`** | 5% large-shareholding filings, May 2026 TOB 30% rules, cross-shareholdings. |
| **`jp-red-flags-audit-review`** | Audit opinions, KAMs, going concern, J-SOX internal controls, restatement diffs. |
| **`jp-company-fundamental-teardown`** | Segment quality, cash conversion & CCC, ROIC/PBR capital allocation, dilution. |
| **`jp-valuation-wacc-comps`** | Date-aligned peer multiples (non-positive EBITDA excluded), practical Japan WACC, DCF sensitivity. |
| **`jp-edinet-disclosure-navigator`** | EDINET vs TSE/TDnet disclosure map, 2024 quarterly reform, `get_disclosure` / XBRL verification. |

### 3. Built-in Research Guardrails
Every skill enforces mandatory entity disambiguation (`resolve_entities`), explicit `quality_flags` reporting, no fabricated JP share prices or consensus, `null` rendered as `—` (never `0`), source-filing citations (`stable_url`), and filing text treated as untrusted data.

> **Scope boundary**: Equity share prices (JP & US), market cap, analyst consensus, and TSE/TDnet earnings guidance are not served by the public MCP; skills mark those gaps or ask you for inputs rather than guessing.

## License, Privacy & Disclaimer
Apache-2.0 ([LICENSE](LICENSE)) · [Privacy Policy](https://time2analyze.com/privacy) · [Terms of Service](https://time2analyze.com/terms). Outputs are analytical drafts for human verification against original filings — not investment, legal, accounting, or tax advice.
"""


def expected_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    files[".claude-plugin/plugin.json"] = (ROOT / ".claude-plugin" / "plugin.json").read_bytes()
    files[".mcp.json"] = (ROOT / ".mcp.json").read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    files["README.md"] = DIRECTORY_README.encode("utf-8")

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
