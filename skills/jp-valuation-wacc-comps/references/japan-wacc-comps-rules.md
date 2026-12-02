# Japan WACC, DCF & Comparable Multiples Guardrails

Distilled from Time2Analyze `/learn` modules (`valuation`, `wacc-practical`, `three-statement-model`, `net-debt`) and practice verification rules (`featureBridges.ts`).

## 1. Practical WACC Derivation in Japan
- **Discount rate ≠ WACC**: WACC is specifically for discounting **Unlevered Free Cash Flow (UFCF)** to arrive at Operating Business Value.
- **Standard CAPM**:
  `Cost of Equity (Ke) = Rf + β_L × ERP`
  - `Rf`: Typically 10-year JGB yield for JPY cash flows.
  - `β_L`: Relevered from peer unlevered betas (`β_U = β_L / [1 + (1 − t) × (D/E)]`) using the target's market-value D/E structure.
  - **Size Risk Premium (SRP)** or company-specific premium: Practitioner adjustment—**not** part of the CAPM identity. Must be independently justified and checked against double-counting with beta or conservative cash-flow forecasts.
- **Observed Cost of Debt (`Kd`) Check**:
  - Cross-check any assumed borrowing rate against the company's disclosed filings:
    `Observed Kd = Interest Expense ÷ ((Opening Interest-Bearing Debt + Closing Interest-Bearing Debt) / 2)`
  - Explain any material gap between observed historical `Kd` and marginal refinancing rate.
- **WACC**:
  `WACC = (E / (D + E)) × Ke + (D / (D + E)) × Kd × (1 − t)`

## 2. DCF Sensitivity & Terminal Value Guardrails
- Forecast horizon should reach a supportable steady state—do not blindly hardcode 3–5 years when a business is mid-turnaround or mid-CapEx cycle.
- Terminal growth rate `g` must stay economically supportable and strictly below `WACC`; if a sensitivity cell is invalid or blank, inspect model assumptions before drawing conclusions.
- When running sensitivity checks (e.g., Base WACC vs Base WACC + 1.0 pp at fixed `g`), record both WACC values, both equity values, and the exact yen/per-share difference in the same unit.

## 3. Comparable Multiples Guardrails
- Align **valuation date (`as_of`)**, **EBITDA period** (LTM vs FY vs NTM), and **currency/scale** across every peer row.
- **Non-positive denominator rule**: If EBITDA ≤ 0 (or Net Income ≤ 0 for P/E), leave the multiple blank (`—`) and state why the company was excluded from peer medians/means.
- Note J-GAAP vs IFRS differences (especially goodwill amortization and legacy operating leases before ASBJ Statement No. 34) when comparing EV/EBITDA across mixed-standard peers.
