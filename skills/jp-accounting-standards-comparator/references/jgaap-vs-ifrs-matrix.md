# J-GAAP vs. IFRS Normalization Matrix (Japan Disclosures)

Distilled from Time2Analyze `/learn` modules (`ifrs-vs-jgaap`, `lease-accounting`, `impairment-testing`, `software-accounting`, `retirement-benefit-accounting`, `non-gaap`).

## 1. Ten High-Impact Differences in Japanese Filings

| Area | J-GAAP (ASBJ) | IFRS (IASB) | Practical Comparison Trap & Normalization Rule |
|---|---|---|---|
| **Goodwill (のれん)** | Amortized systematically (max 20 years) + impairment test when indicators exist. | Not amortized; mandatory annual impairment test (plus indicator-based tests). | Absent impairment, IFRS operating profit is higher by the annual amortization charge. Compare peers on **EBITA** (Operating Profit + Goodwill Amortization) or **EBITDA**, while tracking cumulative goodwill impairment risk. |
| **Leases (リース)** | Legacy J-GAAP kept qualifying operating leases off-balance-sheet; **ASBJ Statement No. 34** (issued 2024-09-13; mandatory for fiscal years beginning on or after 2027-04-01, early adoption permitted for fiscal years beginning on or after 2025-04-01) moves lessees to an on-balance-sheet ROU asset + lease liability model. | Nearly all leases on balance sheet (IFRS 16); P/L splits into depreciation + interest. | Always check the filing period and whether **ASBJ Statement No. 34** has been adopted (or early-adopted). Under legacy J-GAAP vs IFRS 16, IFRS typically shows higher assets, higher debt, and higher EBITDA (because lease cost moves below EBITDA). |
| **Operating Profit (営業利益)** | Strictly defined in a 5-step income statement (Gross → Operating → Ordinary → Pre-tax → Net). | Under IAS 1, no standardized operating-profit subtotal; **IFRS 18** defines operating profit (mandatory for periods beginning on/after **2027-01-01**, early adoption permitted). | Under IAS 1, Japanese IFRS filers often include gains/losses on asset sales or equity-method results in "Operating Profit" (or report a non-GAAP "Core Operating Profit" / 事業利益). Reconcile line by line before comparing operating margins. |
| **Extraordinary Items (特別損益)** | Explicitly separated below Ordinary Profit (e.g., impairment, restructuring, policy-holding disposal gains). | Not permitted; items sit inside operating or other income/expense. | When comparing J-GAAP Operating Profit to IFRS Operating Profit, check whether impairment or disposal gains sit above the line in IFRS and below the line in J-GAAP. |
| **Development & Software Costs** | Research is generally expensed; qualifying software production costs after the research phase may be capitalized under Japanese guidance. | Development costs capitalized when IAS 38 criteria are met. | Do **not** assume J-GAAP expenses all development costs. Check the intangible asset footnote for capitalized software/development and amortization expense. |
| **Retirement Benefits (退職給付)** | In consolidated statements, actuarial differences can be recognized in OCI/net assets and **recycled** into P/L over the chosen recognition period. | Immediate recognition in OCI (IAS 19) with **no recycling** to P/L. | Compare both P/L pension cost and OCI/net-asset impact; do not ignore large unrecognized actuarial losses/gains. |
| **Revenue Recognition** | ASBJ Statement No. 29 (mandatory from FY beginning Apr 2021) is largely converged with IFRS 15. | IFRS 15. | Mostly aligned, though net vs gross (agent vs principal) presentation can still differ across historical periods before FY2021. |
| **Impairment Testing (減損)** | Two-step test: undiscounted cash flows first, then measure impairment using recoverable amount. | One-step test (IAS 36): carrying amount vs recoverable amount directly; reversal permitted for non-goodwill assets. | IFRS tends to recognize impairments earlier (and can reverse non-goodwill impairments), whereas J-GAAP does not reverse impairments. |
| **Equity Securities / Policy Holdings** | Available-for-sale securities (その他有価証券): valuation changes in OCI; **realized gains/losses recycled to P/L** on sale. | IFRS 9 FVTOCI election: valuation changes in OCI with **no recycling to P/L** on sale (transferred directly to retained earnings). | Under J-GAAP, unwinding cross-shareholdings boosts Net Income via extraordinary gains; under IFRS 9 FVTOCI, selling the exact same shares does **not** flow through Net Income. |
| **Cash Flow Classification** | Total cash paid/received is economics-driven, but classification differs. | Interest, dividends, and lease principal/interest can land in different sections (CFO vs CFF/CFI). | **Operating Cash Flow (CFO) is not automatically framework-neutral.** Reconcile interest, dividends, and lease payments before comparing CFO or FCF across J-GAAP and IFRS peers. |

## 2. Four Standards Permitted in Japan
1. **J-GAAP**: Majority of listed companies.
2. **IFRS**: Voluntary adoption (300+ listed issuers, concentrated in large-cap/global firms).
3. **US-GAAP**: Small number of SEC-registered Japanese issuers.
4. **JMIS**: Japan's Modified International Standards (virtually unused).

## Sources & Review Status
- Last verified: 2026-12-05 — ASBJ Statement No. 34 issue date, mandatory date, and early-adoption window.
- ASBJ announcement: https://www.asb-j.jp/jp/accounting_standards/y2024/2024-0913.html
- Other rows in this matrix have not yet been re-checked against primary sources; add a source and date when you do.
