---
name: jp-red-flags-audit-review
description: Conduct a Japanese financial red-flags, audit-opinion, Key Audit Matters (KAM), going-concern (GC), J-SOX internal control, and restatement review using the time2analyze-edinet MCP server. Use when the user asks to screen a Japanese company for accounting red flags, audit risks, KAM changes, going-concern warnings, or filing restatements.
---

# Japan Financial Red Flags, Audit Opinion & Restatement Review

Execute an evidence-backed accounting risk and audit review on a Japanese listed company using `time2analyze-edinet` MCP tools and `references/japan-audit-kam-gc-rules.md`.

## Required Tool Workflow

1. **Resolve the issuer**
   - Call `resolve_entities` (stop if `ambiguous_entity`).
2. **Pull automated risk signals & restatement history**
   - Call `get_company_risk_signals` to retrieve flagged risk indicators.
   - Call `list_disclosure_events` (filtering for corrections/amendments, auditor changes, extraordinary reports, and internal control filings) and `get_restatement_diff` whenever amended filings exist.
3. **Pull multi-period financials to check quantitative red flags**
   - Call `get_financial_series` (3–5 years) to check earnings-vs-operating-cash-flow divergence, receivables/inventory growing faster than revenue, recurring operating losses, net-asset erosion, and DTA-to-net-assets concentration.
4. **Inspect statutory audit & risk disclosures**
   - Call `get_disclosure` and `get_source_evidence` to verify:
     - **Auditor's report** (consolidated and standalone scopes separately): Opinion, Basis for Opinion, Going Concern material uncertainty section, KAMs (description, reason, auditor response), Emphasis/Other Matter paragraphs.
     - **Going-concern notes & covenant disclosures** (and debt maturity/refinancing plans).
     - **J-SOX Internal Control Report (内部統制報告書)**: whether any material weaknesses (開示すべき重要な不備) were reported.
     - **Subsequent events (重要な後発事象)** and **Related-party transactions (関連当事者との取引)**.
5. **Apply Japan audit & GC guardrails**
   - Read `references/japan-audit-kam-gc-rules.md` before interpreting KAM counts, going-concern stages, or auditor changes.

## Required Deliverables

1. **Audit & Filing Integrity Summary**: Consolidated vs standalone audit opinions, KAM lineup (and year-over-year changes), GC note status, J-SOX status, and any restatement/amendment summary (`get_restatement_diff`).
2. **Red-Flag Matrix**: Categorized findings (High / Medium / Watch) across Earnings Quality & Cash Conversion, Audit/KAM/GC, Restatements & Accounting Changes, Internal Controls & Governance—each tied to a specific period and `get_source_evidence` citation.
3. **Follow-Up Investigation List**: Specific footnotes, covenants, or management explanations requiring closer monitoring.

## Verification Checklist (Mandatory)

- **Distinguish consolidated vs standalone audit reports**: An unmodified consolidated opinion does not determine the standalone opinion.
- **Do not treat KAM count as a risk score**: Fewer KAMs does not mean lower risk; read each KAM's text and trace it into the linked footnote.
- **Do not equate a GC note with bankruptcy or absence of a GC note with safety**: Walk the 3-stage split (events casting doubt → feasibility/corroboration of management plans → remaining material uncertainty).
- **Do not treat cash-to-sales as cash runway**: Check actual cash burn, credit lines, debt maturities, and covenants.
- **Respect post-2024 quarterly disclosure scope**: Q1/Q3 exchange earnings releases (Tanshin) do not always carry a statutory cash-flow statement or statutory audit report.
