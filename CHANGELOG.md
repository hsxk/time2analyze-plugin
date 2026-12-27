# Changelog

## 0.4.5 — 2026-12-27

### Changed
- Renamed the MCP server key from `time2analyze-edinet` to `time2analyze` across `.mcp.json`, `mcp_config.json`, `directory-plugin/.mcp.json`, all 9 skills, `evals/mocks/time2analyze/`, and READMEs to reflect unified JP EDINET + US SEC coverage.

## 0.4.4 — 2026-12-27

### Changed
- Kept manifest `description` fields concise English across `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `directory-plugin/.claude-plugin/plugin.json` for clean directory card rendering, while retaining trilingual (EN/JA/ZH) overviews in `README.md` and `directory-plugin/README.md`.

## 0.4.3 — 2026-12-27

### Changed
- Added trilingual (English / Japanese / Chinese) listing descriptions across `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `directory-plugin/.claude-plugin/plugin.json`.
- Added trilingual overview introductions to `README.md`, `directory-plugin/README.md`, and `.github/scripts/sync_directory_plugin.py`.

## 0.4.2 — 2026-12-26

### Changed
- Replaced redundant deprecated `get_source_evidence` calls with canonical `get_disclosure` (`stable_url`) across 5 specialist skills and added a CI guard against deprecated tool aliases.
- Aligned `financial-model-excel-builder`, `render_valuation_xlsx.py`, and `README.md` with user-supplied equity share prices (public MCP does not serve vendor share prices).
- Hardened `render_valuation_xlsx.py` (147 live formulas wrapped with `IFERROR`, `WACC <= g` and negative-EBITDA guards, 0% debt-weight WACC, per-share bridge, zero-error check) and `render_deck.py` (no blank slides on empty segments, negative EBITDA / null FX / overflow guards, consistent `en`/`ja`/`zh` localization).
- Expanded `.github/workflows/mcp-health.yml` and `.github/scripts/test_renderers.py` edge-case coverage.

## 0.4.1 — 2026-12-24

### Added
- **`company-deck-builder`** skill + `references/deck-layout-spec.md`: guides AI agents to produce editable, investment-banking-grade `.pptx` company overview decks for JP EDINET & US SEC companies using `get_company_deck_data`.
- **`financial-model-excel-builder`** skill + `references/excel-model-spec.md`: guides AI agents to produce 100% live-formula `.xlsx` DCF, WACC, EV-to-Equity bridge, 2D sensitivity, and peer comps workbooks using `get_valuation_model_pack` with blank-input readiness checks.
- Updated `evals/mocks/time2analyze-edinet/_server.md`, `rules/AGENTS.md`, and `README.md` with the two new deliverable data pack tools and skills.

## 0.4.0 — 2026-12-21

### Changed
- Aligned all 7 specialist skills, research rules, and manifests with `edinet-mcp v0.5.2` (42+ tools across JP EDINET & US SEC EDGAR, OAuth 2.1 RFC 9728 discovery + `dsmcp_*` Bearer API key).
- Updated `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `README.md` descriptions and keywords to reflect dual-market JP EDINET + US SEC coverage.
- Unified evidence verification guidance on `get_disclosure` (`stable_url`) across `README.md` and `jp-edinet-disclosure-navigator`, removing stale `get_source_evidence` and `as_of` references.

## 0.3.0 — 2026-12-05

### Fixed
- Research rules were not loaded in Claude Code (a `rules/` folder is not a plugin component). They are now injected by a `SessionStart` hook, and each skill carries a short Core Guardrails section.
- `japan-fundamental-framework.md`: replaced a Simplified Chinese phrase with the Japanese term 資本コストや株価を意識した経営.
- Removed an internal source-file name from the WACC/comps reference.

### Changed
- All 7 skill descriptions now include Japanese/Chinese trigger terms and "Not for X → use Y" routing between overlapping skills.
- Output-language rule: reply in the user's language, keep Japanese line-item labels with a translation, state currency and scale.
- Institutional XBRL tools: try once, fall back to `get_disclosure` + `get_source_evidence` on a scope error.
- Fundamental teardown: guidance credibility (業績予想) is labelled "Outside EDINET scope — check TDnet" when no forecast data is returned.
- ASBJ Statement No. 34 issue, mandatory and early-adoption dates added to the comparator, matrix and FDD references.
- Sources and last-verified dates added for the lease standard and the 2026-05-01 TOB / large-shareholding revisions.
- Manifests: `license` and `keywords` added; version 0.3.0.

### Aligned with the live MCP server (checked 2026-12-05)
- All 25 tool names referenced by the skills exist on the server.
- Entity resolution: always pass `edinet_code` after `resolve_entities`; treat tied top confidence as ambiguous even when `data.ambiguous` is false (a bare "三菱" returns four candidates at 0.8, and `get_company_financials` silently picked a fifth company).
- Basis: values are `latest_corrected` only; as-reported / point-in-time are not available yet.
- No share prices, market cap, consensus or guidance in this release; valuation asks the user for market inputs instead.
- `get_source_evidence` returns filing metadata and a stable URL, not excerpts; cite stable URLs, never download links.
- `get_company_financials` replaces `get_financial_series` in workflows; teardown uses the segment tools; industry context is a quartile bucket; JSIC vs TSE 33-sector note; period-mixing and fraction-ratio rules; tool-error recovery protocol.
- Eval mocks now mirror the real response envelope.

### Added
- `scripts/check_manifests.py` and a GitHub Actions workflow (`validate.yml`) running it plus `claude plugin validate`.
- `evals/` suite: 7 trigger cases and 2 guardrail cases with a mocked MCP server.

## 0.2.0
- Skills 4–7: audit red flags, fundamental teardown, WACC/comps, disclosure navigator.
