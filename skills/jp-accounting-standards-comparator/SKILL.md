---
name: jp-accounting-standards-comparator
description: Compare Japanese listed companies across different accounting standards (J-GAAP, IFRS, US-GAAP) on an aligned basis using the time2analyze-edinet MCP server. Use when the user compares Japanese peers with mixed accounting standards, asks why operating profit/EBITDA/ROE differs between J-GAAP and IFRS filers, or needs J-GAAP-to-IFRS normalization adjustments.
---

# Japan Accounting Standards Comparator (J-GAAP vs IFRS / US-GAAP)

Compare Japanese listed companies across accounting frameworks without falling into "apples-to-oranges" traps, using `time2analyze-edinet` MCP tools and `references/jgaap-vs-ifrs-matrix.md`.

## Required Tool Workflow

1. **Resolve all companies & confirm accounting standards**
   - Call `resolve_entities` for each target company (stop if `ambiguous_entity`).
   - Call `get_company_snapshot` and `get_company_financials` for each company to confirm the exact adopted accounting standard (J-GAAP, IFRS, US-GAAP, or JMIS) and fiscal year-end.
2. **Pull aligned multi-period & peer data**
   - Call `compare_companies` for the peer group and `get_financial_series` (3–5 years) for each company.
   - Inspect `quality_flags`—never treat `null` cells flagged as non-comparable as `0`.
   - Call `search_metric_catalog` if metric definitions need confirmation.
3. **Inspect framework-sensitive footnotes**
   - Call `get_disclosure` and `get_source_evidence` (and `get_xbrl_statement_blocks` / `explain_xbrl_concept` if institutional XBRL scope is enabled) to verify:
     - **Goodwill**: carrying balance, annual amortization (J-GAAP) vs impairment losses (IFRS/J-GAAP).
     - **Leases**: whether a J-GAAP filer has adopted **ASBJ Statement No. 34** (or still keeps qualifying operating leases off-balance-sheet under legacy J-GAAP).
     - **Operating profit definition**: for IFRS filers, whether **IFRS 18** is adopted (mandatory for periods beginning on or after Jan 1, 2027; early adoption permitted) vs IAS 1 management-defined subtotals; for J-GAAP filers, separate Operating Profit, Ordinary Profit (経常利益), and Extraordinary Items (特別損益).
     - **R&D and software capitalization**: check capitalized software/development assets vs expensed R&D (do not assume all J-GAAP development costs are expensed).
     - **Retirement benefits & OCI**: check actuarial gain/loss recycling under J-GAAP vs immediate OCI recognition under IAS 19.
     - **Cash flow classification**: check where interest paid/received, dividends, and lease payments sit in CFO vs CFF.
4. **Consult the comparison matrix**
   - Read `references/jgaap-vs-ifrs-matrix.md` before proposing normalization adjustments.

## Required Deliverables

1. **Framework Profile Table**: Company, Fiscal Year-End, Adopted Standard, ASBJ No. 34 / IFRS 18 Adoption Status, Goodwill Balance & Treatment.
2. **As-Reported vs. Aligned Comparison Table**:
   - Revenue, Operating Profit (and Margin), Goodwill Amortization add-back (EBITA), EBITDA, Operating Cash Flow, Free Cash Flow, Total Assets, Equity Ratio, ROE.
   - Show **As-Reported**, **Framework Normalization Adjustment** (only where verifiable from filings), and **Aligned Basis** side by side.
3. **Key Distortion Drivers**: Plain-language explanation of how much of the margin/multiple/ROE gap is accounting mechanics vs real economic performance.

## Verification Checklist (Mandatory)

- **No binary caricatures**: Do not reduce J-GAAP vs IFRS to "rules vs principles" or assume "all J-GAAP R&D is expensed" or "operating cash flow is framework-neutral."
- **Check adoption dates**: Always verify ASBJ Statement No. 34 (for J-GAAP leases) and IFRS 18 (for IFRS operating profit) against the filing's actual period end date.
- **No fabricated adjustments**: If a footnote does not disclose goodwill amortization or operating lease commitments, leave the adjustment as `Not disclosed` and keep the remaining framework gap visible.
- **Cite every number**: Attach filing type, period end date, and `get_source_evidence` source links.
