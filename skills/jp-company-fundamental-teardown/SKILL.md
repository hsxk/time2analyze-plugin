---
name: jp-company-fundamental-teardown
description: Produce a structured, evidence-backed fundamental equity research teardown of a Japanese listed company (business model, profitability, cash-flow quality, ROIC & capital allocation, guidance track record, credit & EPS dilution) using the time2analyze-edinet MCP server. Use when the user asks for a deep-dive company analysis, fundamental teardown, earnings quality review, or investment research memo on a Japanese stock.
---

# Japan Listed Company Fundamental Teardown

Deliver an institutional-grade fundamental research memo on a Japanese listed company using `time2analyze-edinet` MCP tools and `references/japan-fundamental-framework.md`.

## Required Tool Workflow

1. **Resolve & load research bundle**
   - Call `resolve_entities` (stop if `ambiguous_entity`).
   - Call `get_company_research_bundle` and `get_company_snapshot` for identity, valuation, fundamentals, industry percentiles, recent events, and risk flags.
2. **Pull multi-period financials & industry context**
   - Call `get_financial_series` (5 years where available) covering revenue, gross profit, SG&A, operating profit, net income, CFO, CapEx, FCF, total assets, invested capital, interest-bearing debt, cash, equity, dividends, and share count.
   - Call `get_company_financials` for the latest full financial statements.
   - Call `get_industry_context` to benchmark margins, growth, leverage, and capital efficiency against sector peers.
3. **Inspect qualitative disclosures & recent catalysts**
   - Call `list_disclosure_events` (bounded window) and `get_company_risk_signals`.
   - Call `get_disclosure` and `get_source_evidence` to review:
     - **Segment reporting** (revenue, profit, and asset breakdown by segment)
     - **MD&A and management guidance** (initial guidance vs actuals / revisions)
     - **Capital allocation & shareholder returns** (dividends, DOE/payout ratio policy, buybacks, TSE PBR/cost-of-capital response)
     - **Dilutive instruments** (convertible bonds, stock acquisition rights / 新株予約権, treasury shares)
4. **Apply the 5-pillar Japan framework**
   - Read `references/japan-fundamental-framework.md` before scoring profitability, cash conversion, ROIC, and credit/dilution risk.

## Required Deliverables

1. **Executive Snapshot**: Business overview, accounting standard, fiscal year-end, key valuation/fundamental metrics vs industry percentile, and 3-bullet thesis/risk summary.
2. **5-Year Financial & Cash-Flow Table**: Revenue growth, Gross/Operating margins, SG&A ratio, CFO, CapEx, FCF, and Cash Conversion (`CFO / Operating Profit` or `FCF / Net Income`).
3. **ROIC & Capital Allocation Assessment**: ROIC vs ROE decomposition (operating efficiency vs leverage), reinvestment rate, dividends/buybacks, and balance-sheet cash/cross-shareholding drag.
4. **Guidance, Credit & Dilution Check**: Management guidance credibility, net leverage & interest coverage, and potential EPS dilution overhang.
5. **Evidence & Caveats**: All `quality_flags`, `as_of` dates, and `get_source_evidence` citations.

## Verification Checklist (Mandatory)

- **Confirm accounting standard first**: State J-GAAP / IFRS / US-GAAP at the top before interpreting margins or cash flows.
- **Reconcile profits to cash**: Explicitly flag multi-year gaps between operating profit and operating cash flow (working-capital buildup, inventory/receivables bloat, or non-cash gains).
- **Separate recurring operations from one-offs**: Strip extraordinary gains/losses (e.g., policy-shareholding disposals) when judging sustainable ROE/ROIC.
- **No raw internal IDs**: Present human-readable labels, units, and period end dates; cite filing sources via `get_source_evidence`.
