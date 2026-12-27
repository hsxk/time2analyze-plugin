# Time2Analyze Plugin

[![Validate](https://github.com/hsxk/time2analyze-plugin/actions/workflows/validate.yml/badge.svg)](https://github.com/hsxk/time2analyze-plugin/actions/workflows/validate.yml)
[![MCP Health](https://github.com/hsxk/time2analyze-plugin/actions/workflows/mcp-health.yml/badge.svg)](https://github.com/hsxk/time2analyze-plugin/actions/workflows/mcp-health.yml)
[![Claude Directory](https://img.shields.io/badge/Claude%20Directory-Live-102342)](https://claude.ai/directory/time2analyze)

**English** — Pull **Japanese EDINET** and **US SEC EDGAR** statutory filings directly into **Claude (Web / Desktop / Cowork / Code)** and **Antigravity** — then turn them into editable `.pptx` company decks, live-formula `.xlsx` DCF/Comps models, or source-cited Japan M&A and accounting reviews.

**日本語** — 日本の **EDINET**（有価証券報告書等）および米国の **SEC EDGAR** の法定開示データを **Claude (Web / Desktop / Cowork / Code)** や **Antigravity** に直接取り込み、編集可能な `.pptx` 企業概要資料、数式付き `.xlsx` DCF/マルチプル評価モデル、出典付きの日本 M&A・会計・ガバナンス分析を作成できます。

**中文** — 将日本 **EDINET**（有价证券报告书等）与美国 **SEC EDGAR** 官方披露数据直接接入 **Claude (Web / Desktop / Cowork / Code)** 与 **Antigravity**，快速生成可编辑的 `.pptx` 公司概览演示文稿、带动态公式的 `.xlsx` DCF/可比公司估值模型，以及附带原始公告引用的日本 M&A、会计与治理分析。

## Quick Start

### Claude Official Directory (Recommended — Web, Desktop, Cowork & Code)
Install directly from the official Anthropic Claude Directory: **[claude.ai/directory/time2analyze](https://claude.ai/directory/time2analyze)** (one-click OAuth 2.1 connect + auto-updates).

### Claude Code CLI (Direct GitHub Marketplace)
```bash
claude plugin marketplace add hsxk/time2analyze-plugin
claude plugin install time2analyze@time2analyze
```

### Antigravity
```bash
git clone https://github.com/hsxk/time2analyze-plugin.git ~/.gemini/config/plugins/time2analyze
```

### API Key
Generate a `dsmcp_*` key at [time2analyze.com/mcp](https://time2analyze.com/mcp) (or use OAuth 2.1 discovery where supported). Endpoint: `https://mcp.time2analyze.com/mcp`.

---

## What You Get

### 1. Remote Disclosure MCP (`time2analyze-edinet`)
47 active read-only tools across Japan EDINET and US SEC:
- **Deliverable packs**: `get_company_deck_data` (PPTX data pack), `get_valuation_model_pack` (DCF / WACC / Bridge / Comps pack)
- **Fundamentals & segments**: multi-period financials, screening, cross-market peer comparison, unified `get_company_segments`, `>=10%` customers
- **Filings, ownership & market inputs**: 10-K/20-F/10-Q narratives, Form 4 / 13D / 5%-rule holdings, TOB/buybacks, restatement diffs, JGB/UST yield curves, Damodaran ERP/betas, FX, funds, and raw XBRL
- Every figure is **latest-corrected** with `stable_url` filing citations and explicit `quality_flags` (missing inputs stay `null`, never `0`).

### 2. Nine Specialist & Deliverable Skills (`skills/`)

**Deliverable Builders (JP EDINET + US SEC)**
| Skill | Output |
|---|---|
| **`company-deck-builder`** | Editable 16:9 `.pptx` company overview deck via `get_company_deck_data` + bundled `render_deck.py` (native charts, sources & omissions slide). |
| **`financial-model-excel-builder`** | 9-sheet live-formula `.xlsx` (`Assumptions`, `Historical`, `WACC`, `DCF`, `Bridge`, `Sensitivity`, `PeerComps`, `Checks`, `Sources`) via `get_valuation_model_pack` + `render_valuation_xlsx.py`. |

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

---

## Upgrading

- **Claude Code / Cowork**: Updates automatically when installed from the official Claude Marketplace, or run `claude plugin update time2analyze@time2analyze`.
- **Antigravity**: Pull the latest `main` branch in your local plugin directory.

## Development & Release

```bash
python3 .github/scripts/check_manifests.py                    # manifest sync, directory-plugin guard, skills
claude plugin validate . --profile directory --strict         # root plugin schema check
claude plugin validate ./directory-plugin --profile directory --strict  # Anthropic Directory submission check
claude plugin eval .                                          # mocked skill trigger & guardrail evals
```

Releases are automated via `.github/workflows/release.yml` (`workflow_dispatch` or `vX.Y.Z` tag): validates, bumps all manifests (including `directory-plugin/.claude-plugin/plugin.json`) + `CHANGELOG.md`, packages a `.zip`, and publishes a GitHub Release. See [docs/ANTHROPIC_DIRECTORY.md](docs/ANTHROPIC_DIRECTORY.md) for Anthropic Official Directory submission & maintenance notes.

## License, Privacy & Disclaimer
Apache-2.0 ([LICENSE](LICENSE)) · [Privacy Policy](https://time2analyze.com/privacy) · [Terms of Service](https://time2analyze.com/terms). Outputs are analytical drafts for human verification against original filings — not investment, legal, accounting, or tax advice.
