# Japan FDD Classification & Bridge Guardrails

Distilled from Time2Analyze `/learn` modules (`financial-dd-valuation`, `fdd-workpapers`, `net-debt`, `working-capital-ccc`).

## 1. Value Scope & Bridge Formulas

Keep value definitions consistent across the entire memo:
- **Operating Business Value (Operating EV)**: Present value of operating FCF (or `Normalized EBITDA × EV/EBITDA`).
- **Broad Total Firm Value**: `Operating Business Value + Separately Valued Non-Operating Assets` (idle real estate, excess investment securities / cross-shareholdings not in operating cash flow).
- **Adjusted Net Debt**:
  `Gross Interest-Bearing Debt + Debt-Like Items − Unrestricted Cash − Cash-Like Items`
- **Implied Equity Value**:
  `Operating Business Value + Non-Operating Assets − Adjusted Net Debt − Non-Controlling Interests (NCI) & Other Claims`
- **After-Tax Debt-Like Adjustment** (when tax-deductible on settlement):
  `After-Tax Debt-Like = Gross Debt-Like Item × (1 − Effective Tax Rate)`

Never double-count:
- Cash netted inside Net Debt must NOT also be included in Non-Operating Assets.
- Non-operating securities whose dividends are excluded from Normalized EBITDA may be valued separately as Non-Operating Assets (net of liquidation tax where appropriate).

## 2. Normalized Working Capital (NWC) Rules

Standard completion-accounts reconciliation:
- `Reported NWC = Trade Receivables + Inventory − Trade Payables`
- `Adjusted Receivables = Receivables − Non-Recoverable / Long-Overdue Receivables`
- `Adjusted Inventory = Inventory − Obsolete / Slow-Moving Inventory`
- `Operating Payables = Payables − Debt-Like Payables (e.g., CapEx payables, overdue tax/social insurance, non-trade financing payables)`
- `Normalized NWC = Adjusted Receivables + Adjusted Inventory − Operating Payables`
- `Closing Price Adjustment = Actual Closing NWC − Target NWC (Peg)`

**Critical guardrail**: If a payable is reclassified to **Debt-Like** (reducing Equity Value yen-for-yen), it **must be removed from Operating Payables** in NWC so it is not deducted twice.

## 3. Japan-Specific Items to Check in EDINET Filings

| Item | Japanese Filing Context | Typical FDD Treatment |
|---|---|---|
| **Retirement Benefit Liability (退職給付に係る負債)** | Under J-GAAP, unrecognized actuarial differences/prior service cost sit in OCI/net assets and are amortized into P/L over time. | Review funded status (DBO vs plan assets) in the retirement note; unfunded deficit is frequently proposed as Debt-Like (often after-tax). |
| **Leases (リース債務 / オペレーティング・リース)** | Check whether the J-GAAP issuer has adopted **ASBJ Statement No. 34** (issued 2024-09-13; mandatory for fiscal years beginning on or after 2027-04-01, early adoption permitted for fiscal years beginning on or after 2025-04-01); pre-adoption operating leases may sit off-balance-sheet in footnotes. | Align lease treatment with EBITDA definition (if lease expense is excluded from EBITDA, include lease liabilities in Debt/Debt-Like). |
| **Cross-Shareholdings (政策保有株式)** | Disclosed in Part 4 ("Status of Shareholdings"). Unwinding creates one-off disposal gains in extraordinary or non-operating income. | Strip one-off disposal gains from Normalized EBITDA; evaluate whether remaining holdings are non-operating assets (consider tax on unrealized gains and commercial dependency). |
| **Asset Retirement Obligations (資産除去債務)** | Common in retail, restaurants, factories, and leased offices. | Inspect footnote balance and discount rate; often evaluated as Debt-Like (after-tax). |
| **CapEx Payables (設備関係支払手形・未払金)** | Japanese balance sheets often separate or disclose notes/payables for facilities. | Reclassify out of operating NWC into Debt-Like. |
| **Deferred Tax Assets (繰延税金資産)** | Recoverability depends on J-GAAP company classification (Categories 1–5). | Do not automatically treat DTA as cash-like; flag recoverability risk if earnings are volatile. |
| **Seasonality & Intra-Month Cash** | Public EDINET filings only show quarter-end/year-end snapshots. | Flag that a 12-month average NWC peg and intra-month minimum cash requirement cannot be confirmed from public filings alone—list as VDR follow-up items. |
