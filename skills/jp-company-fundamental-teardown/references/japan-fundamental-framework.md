# Japan Fundamental Research 5-Pillar Framework

Distilled from Time2Analyze `/learn` modules (`research-methodology`, `how-to-analyze`, `cashflow-analysis`, `sga-analysis`, `inventory-analysis`, `roic-capital-allocation`, `guidance-analysis`, `shareholder-returns`, `eps-dilution`, `credit-analysis`).

## Pillar 1: Earnings Quality & Segment Drivers
- Always decompose consolidated revenue and operating profit by **disclosed segment** (and geographic region where material).
- Track **SG&A ratio** alongside gross margin to distinguish fixed-cost operating leverage from structural cost creep.
- Separate recurring operating earnings from non-operating / extraordinary items (J-GAAP) or other income/expense (IFRS).

## Pillar 2: Cash Flow Conversion & Working Capital
- Compare **Operating Cash Flow (CFO)** to **Operating Profit** and **Net Income** over 3–5 years.
- Inspect **Cash Conversion Cycle (CCC)** drivers: Receivables days (DSO), Inventory days (DIO), and Payables days (DPO). Rising DIO alongside slowing sales is a classic margin-compression / obsolescence warning.
- Check **Maintenance vs Growth CapEx** in MD&A / capital-expenditure disclosures before calling positive or negative FCF "good" or "bad."

## Pillar 3: ROIC & TSE Capital Allocation Discipline
- Decompose **ROE** (`Net Margin × Asset Turnover × Financial Leverage`) and pair it with **ROIC** (`NOPAT / Invested Capital`) so leverage or excess cash does not mask weak core returns.
- For TSE Prime / Standard issuers trading near or below **PBR 1.0x**, check disclosures on **"Action to Implement Management That Is Conscious of Cost of Capital and Stock Price"** (資本コストや株価を意識した経営): target ROE/ROIC, cash deployment, cross-shareholding reduction, dividend policy (payout ratio / DOE), and share buybacks + cancellations.

## Pillar 4: Guidance Credibility (業績予想)
- Japanese issuers commonly publish full-year management guidance at the start of the fiscal year and revise when materiality thresholds are crossed.
- Track whether management is **chronically conservative** (initial guidance repeatedly beaten via mid-year upward revisions) or **over-optimistic** (late-year downward revisions).
- **Data scope**: The Time2Analyze server does not provide company earnings guidance in this release. Initial forecasts and revisions (業績予想 / 業績予想の修正) are published mainly through TSE/TDnet (Tanshin and timely disclosure), which may be outside EDINET coverage. If the tools return no forecast history, mark this pillar `Outside EDINET scope — check TDnet`, optionally use the YuHo MD&A outlook text, and never reconstruct guidance hit rates from memory.

## Pillar 5: Credit Cushion & EPS Dilution
- **Credit**: Check Net Debt / EBITDA, Interest Coverage (`Operating Profit / Interest Expense`), short-term debt maturity wall, and liquidity cushion.
- **EPS Dilution**: Check treasury stock, stock options / restricted stock, and convertible bonds (CB / MSワラント) to compare Basic EPS vs Diluted EPS and flag overhang.
