---
name: jp-edinet-disclosure-navigator
description: Navigate Japanese statutory and exchange disclosure documents (YuHo Annual Securities Reports, Semi-Annual Reports, Tanshin earnings releases, Extraordinary Reports, Large Shareholding Reports, Tender Offer filings) and trace verified XBRL/text evidence using the time2analyze-edinet MCP server. Use when the user asks where to find specific Japanese disclosure facts, how EDINET vs TDnet documents differ, or needs source-verified filing lookups and XBRL traceability.
---

# Japan EDINET Disclosure Navigator & Evidence Verification

Locate the right Japanese disclosure document, resolve filing-regime boundaries, and verify facts against primary EDINET sources using `time2analyze-edinet` MCP tools and `references/japan-disclosure-map.md`.

## Required Tool Workflow

1. **Resolve entity & discover available catalog metadata**
   - Call `resolve_entities` (stop if `ambiguous_entity`).
   - Reference `edinet://catalog/document-types`, `edinet://catalog/event-types`, or `search_metric_catalog` when mapping user questions to statutory document types or canonical metrics.
2. **Search & retrieve the right filing type**
   - Call `search_disclosures` or `list_disclosure_events` with bounded date ranges and document/event types.
   - Call `get_disclosure` to inspect filing structure and relevant sections.
   - If an amendment/correction exists, call `get_restatement_diff` to inspect what changed rather than silently using one version.
3. **Verify exact evidence & XBRL facts**
   - Call `get_source_evidence` to obtain stable source links, section/table coordinates, and concise excerpts for every material fact.
   - For institutional users who explicitly need XBRL-level verification, use `lookup_xbrl_facts`, `get_document_fact_table`, `search_xbrl_taxonomy`, `get_xbrl_statement_blocks`, or `explain_xbrl_concept`.
4. **Apply Japan disclosure-regime rules**
   - Read `references/japan-disclosure-map.md` before choosing between Annual Reports (YuHo), Semi-Annual Reports, Earnings Releases (Tanshin), Extraordinary Reports, or holder/bidder filings.

## Required Deliverables

1. **Filing Route & Document Selection**: Which Japanese disclosure document answers the question (and why), plus its statutory basis (FIEA/EDINET vs TSE/TDnet vs Voluntary IR) and audit/assurance status.
2. **Verified Findings Table**: Fact / Metric, Disclosed Value & Unit, Period End Date, Filing Type & Filed Date, `as_of` / Amendment Status, and Source Link (`get_source_evidence`).
3. **Scope & Quality Notes**: Explicit disclosure of any `quality_flags` (`partial_result`, `corrected_source`, `no_data`, `bounded_scan`) and any items outside EDINET scope (e.g., voluntary IR decks or exchange-only disclosures).

## Verification Checklist (Mandatory)

- **Respect the April 2024 quarterly reform**: Statutory Q1/Q3 Quarterly Reports (四半期報告書) were abolished from April 2024; H1 uses the statutory Semi-Annual Report (半期報告書, generally 45 days for ordinary listed issuers / 60 days for specified business companies), while Q1/Q3 rely on exchange-rule Tanshin earnings releases.
- **Do not treat YuHo vs Tanshin as a simplistic "final vs preliminary" hierarchy**: Explain timing, legal basis, audit/review scope, and correction risk accurately.
- **Never fabricate missing filings or numbers**: If `no_data` or `null` is returned, report it transparently.
- **Human-readable output by default**: Present filing names, period end dates, and disclosed line-item labels rather than raw internal IDs unless the user specifically asks for XBRL concept details.
