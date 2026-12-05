# Changelog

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

### Added
- `scripts/check_manifests.py` and a GitHub Actions workflow (`validate.yml`) running it plus `claude plugin validate`.
- `evals/` suite: 7 trigger cases and 2 guardrail cases with a mocked MCP server.

## 0.2.0
- Skills 4–7: audit red flags, fundamental teardown, WACC/comps, disclosure navigator.
