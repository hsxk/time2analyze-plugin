# Time2Analyze Plugin (EDINET & SEC MCP + 9 Financial & Deliverable Skills)

Evidence-backed Japanese EDINET & US SEC disclosure research and deliverable generation for AI agents. This plugin bundles the **[Time2Analyze](https://time2analyze.com/mcp) remote disclosure MCP server** with **9 specialist Agent Skills** (7 Japan financial/M&A/valuation/audit/governance domain skills + 2 cross-market PPTX deck & live-formula Excel financial model builder skills).

Compatible with **Claude Code / Cowork**, **Antigravity**, and MCP-enabled editors.

## What's Included

### 1. Remote MCP Server (`time2analyze-edinet`)
- Endpoint: `https://mcp.time2analyze.com/mcp` (Streamable HTTP, Bearer API Key `dsmcp_*` or OAuth 2.1 RFC 9728 discovery)
- 49 active read-only disclosure tools across JP EDINET & US SEC entity resolution, company financials, multi-period series, disclosures/restatements, screening/peer comparison, JP & US business segments, ownership/capital actions, major customers, filing narratives, insider/governance, valuation market inputs (JGB/US Treasury yields, Damodaran ERP/betas, FX, US equity prices), deliverable data packs (`get_company_deck_data`, `get_valuation_model_pack`), funds, and institutional XBRL facts.
- Latest-corrected filing semantics, explicit `quality_flags`, and stable document evidence traceability via `get_disclosure`.
- **Authentication**: Generate a `dsmcp_*` API key at [time2analyze.com/mcp](https://time2analyze.com/mcp) and pass `Authorization: Bearer dsmcp_...` in clients that do not run interactive OAuth 2.1 discovery.

### 2. Nine Specialist & Deliverable Skills (`skills/`)
| Skill | Purpose |
|---|---|
| **`jp-fdd-qoe-bridge`** | M&A financial due diligence: Quality of Earnings (QoE), Net Debt / Debt-like items (after-tax), Normalized Working Capital (NWC) with zero double-counting checks, and EV-to-Equity bridges. |
| **`jp-accounting-standards-comparator`** | Cross-standard peer comparison (J-GAAP vs IFRS / US-GAAP) covering goodwill amortization, ASBJ Statement No. 34 leases, IFRS 18 operating profit, OCI recycling, and cash-flow classification traps. |
| **`jp-governance-tob-ownership`** | Japan corporate governance, 5% large-shareholding filings, post-May 2026 TOB 30% rules, cross-shareholdings & deemed holdings, and post-March 2025 reclassification checks. |
| **`jp-red-flags-audit-review`** | Financial red flags, consolidated vs standalone audit opinions, KAM tracing, 3-stage going-concern assessment, J-SOX internal controls, and restatement diff review. |
| **`jp-company-fundamental-teardown`** | 5-pillar fundamental equity research teardown: segment earnings quality, cash-flow conversion & CCC, ROIC/TSE PBR capital allocation, guidance credibility, and credit/EPS dilution. |
| **`jp-valuation-wacc-comps`** | Date-aligned peer comparable multiples (with mandatory non-positive EBITDA exclusion), practical Japan WACC derivation verified against disclosed debt cost, and 2D DCF sensitivity analysis. |
| **`jp-edinet-disclosure-navigator`** | Japan disclosure map (EDINET FIEA statutory vs TSE/TDnet vs voluntary IR, post-April 2024 quarterly reform) and `get_disclosure` / XBRL verification workflow. |
| **`company-deck-builder`** | Build editable, investment-banking-grade `.pptx` company overview decks for JP EDINET & US SEC companies from `get_company_deck_data` with explicit omissions and `stable_url` citations. |
| **`financial-model-excel-builder`** | Build 100% live-formula `.xlsx` DCF, WACC, EV-to-Equity bridge, 2D sensitivity, and peer comps workbooks for JP EDINET & US SEC companies from `get_valuation_model_pack` with blank-input readiness checks. |

### 3. Research Rules (`rules/AGENTS.md`)
Guardrails for entity disambiguation, `quality_flags` disclosure, evidence citation, output language, and treating filing text as untrusted data.

- **Claude Code**: injected at the start of every session by the plugin's `SessionStart` hook (`hooks/hooks.json`). Claude Code does not load a `rules/` folder on its own.
- **Every skill** also carries a short "Core Guardrails" section, so the minimum rules apply even in clients that do not run plugin hooks.

### Data scope note
The MCP server covers Japanese EDINET (FIEA statutory filings) and US SEC EDGAR filings. In Japan, management forecasts and forecast revisions (業績予想 / 業績予想の修正) and Q1/Q3 Tanshin are published mainly through TSE/TDnet; where those are not returned, the skills label the gap as outside EDINET scope rather than estimating it.

## Installation

### Claude Code / Claude Cowork
```bash
claude plugin marketplace add hsxk/time2analyze-plugin
claude plugin install time2analyze@time2analyze
```

Local development / testing:
```bash
claude --plugin-dir ./time2analyze-plugin
```

### Antigravity
Clone or symlink this repository into your Antigravity plugins directory:
```bash
git clone https://github.com/hsxk/time2analyze-plugin.git ~/.gemini/config/plugins/time2analyze
```
The plugin loads automatically on your next turn.

### Upgrading
- **Claude Code / Cowork**: `claude plugin update time2analyze@time2analyze`
- **Antigravity**: `git -C ~/.gemini/config/plugins/time2analyze pull`
- The `SessionStart` hook (`scripts/session_start.sh`) performs a lightweight 24h-cached version check (1.5s timeout, silent offline) and surfaces an upgrade notice when a newer release is published. Set `TIME2ANALYZE_NO_UPDATE_CHECK=1` to disable it.

## Development & Automated Release

```bash
python3 scripts/check_manifests.py   # manifests in sync, skill frontmatter, reference paths
claude plugin validate .             # Claude Code schema checks
claude plugin eval .                 # behaviour evals (uses model calls on your account)
```

- **Automated Release & Claude Marketplace Publishing (`.github/workflows/release.yml`)**: Run the **release** workflow from GitHub Actions (`patch` / `minor` / `major` or explicit version, with optional `dry_run`) — or push a `vX.Y.Z` tag. The workflow validates manifests and Claude Code schema, bumps `plugin.json` / `.claude-plugin/plugin.json` / `.claude-plugin/marketplace.json` + `CHANGELOG.md`, packages `time2analyze-plugin-vX.Y.Z.zip`, pushes the tag, and publishes a GitHub Release so both Claude Code Marketplace and the `SessionStart` upgrade notifier immediately detect the new version.

`plugin.json` / `mcp_config.json` (Antigravity) and `.claude-plugin/plugin.json` / `.mcp.json` (Claude Code) are kept in sync by `scripts/check_manifests.py`, which CI runs on every pull request.

### Evals (`evals/`)
- `trigger-*`: Japanese and Chinese prompts that should activate each skill (`tool_used: Skill` graders).
- `guard-*`: guardrail checks — stopping on `ambiguous_entity`, and excluding non-positive EBITDA from multiples.
- MCP calls are answered by mocks in `evals/mocks/time2analyze-edinet/`, so evals never hit the production server. Save a real `tools/list` response as `evals/mocks/time2analyze-edinet/_tools.json` to give the mocks the real tool schemas.

## Works Well With
For general global financial modeling (generic `/dcf`, `/comps`, `/lbo`, IC memos), you can pair this plugin with Anthropic's open-source [`anthropics/financial-services`](https://github.com/anthropics/financial-services) plugins while using **Time2Analyze** as your JP EDINET & US SEC disclosure source and Japan-specific rule layer.

## Disclaimer
All outputs generated by these skills are analytical drafts staged for human review and verification against original statutory filings. They do not constitute investment, legal, accounting, or tax advice.

## License
Apache-2.0 — see [LICENSE](LICENSE).
