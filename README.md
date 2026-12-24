# Time2Analyze Plugin

Pull **Japanese EDINET** and **US SEC EDGAR** statutory filings directly into **Claude Code / Cowork** and **Antigravity** — then turn them into editable `.pptx` company decks, live-formula `.xlsx` DCF/Comps models, or source-cited Japan M&A and accounting reviews.

## Quick Start

### Claude Code / Cowork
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

### 3. Guardrails (`rules/AGENTS.md`)
Loaded at session start via `hooks/hooks.json` (`scripts/session_start.sh`): mandatory entity disambiguation, explicit `quality_flags`, no fabricated JP share prices or consensus, `null` rendered as `—` (never `0`), and filing text treated as untrusted data.

> **Scope boundary**: Japanese share prices, market cap, analyst consensus, and TSE/TDnet earnings guidance are not served by the MCP; skills mark those gaps or ask you for inputs rather than guessing.

---

## Upgrading

- **Claude Code**: `claude plugin update time2analyze@time2analyze`
- **Antigravity**: `git -C ~/.gemini/config/plugins/time2analyze pull`

`scripts/session_start.sh` checks once every 24h (1.5s timeout, silent offline) whether a newer version is on `main` and shows a short notice. Set `TIME2ANALYZE_NO_UPDATE_CHECK=1` to disable it.

## Development & Release

```bash
python3 scripts/check_manifests.py   # manifest sync, frontmatter, references, mock tools
claude plugin validate .             # Claude Code schema check
claude plugin eval .                 # mocked skill trigger & guardrail evals
```

Releases are automated via `.github/workflows/release.yml` (`workflow_dispatch` or `vX.Y.Z` tag): validates, bumps all three manifests + `CHANGELOG.md`, packages a `.zip`, and publishes a GitHub Release so Claude Marketplace and the upgrade notifier pick up the new version.

## License, Privacy & Disclaimer
Apache-2.0 ([LICENSE](LICENSE)) · [Privacy Policy](https://time2analyze.com/privacy) · [Terms of Service](https://time2analyze.com/terms). Outputs are analytical drafts for human verification against original filings — not investment, legal, accounting, or tax advice.
