# Japan Audit Report, KAM & Going Concern Guardrails

Distilled from Time2Analyze `/learn` modules (`audit-report-kam`, `going-concern`, `red-flags`, `fraud-risk-audit`, `internal-control-jsox`, `accounting-changes-errors`, `subsequent-events`).

## 1. Reading the Japanese Auditor's Report (Order Matters)
Read top to bottom:
1. **Opinion (監査意見)**: Check whether "present fairly, in all material respects" appears intact. Modified opinions are Qualified (限定付適正), Adverse (不適正), or Disclaimer (意見不表明).
2. **Basis for Opinion**: For modified opinions, read why (material misstatement vs insufficient audit evidence) and any quantified effect.
3. **Material Uncertainty Related to Going Concern (継続企業の前提に関する重要な不確実性)** (when present).
4. **Key Audit Matters (KAM / 監査上の主要な検討事項)**: Mandatory for most FIEA-audited entities from fiscal years ending on or after **March 31, 2021**. Each KAM has three parts: description, reason for selection, and auditor's response. Use KAMs as an index into the exact financial-statement notes (e.g., goodwill impairment, DTA recoverability, revenue recognition, inventory valuation).
5. **Emphasis of Matter / Other Matter**: Highlights properly disclosed items or audit-scope matters; **does not modify the opinion**.
6. **Other Information**: Auditor reads MD&A and business risks for material inconsistencies, but expresses no audit opinion on them.

**Scope rule**: Where both consolidated and standalone statements exist, read both audit reports—they cover different scopes. Earnings releases (Tanshin) normally do not carry the statutory auditor's report.

## 2. Going Concern (継続企業の前提) Three-Stage Split
- **Stage 1 — Events casting significant doubt**: Recurring operating losses, negative operating cash flow, net liabilities, covenant breach, loss of key market. Their existence alone does **not** mandate a GC note.
- **Stage 2 — Management's mitigating plans**: Refinancing, new credit facilities, equity raises, asset sales, restructuring. Test two things: **executability** and **counterparty corroboration**.
- **Stage 3 — Material uncertainty**: If material uncertainty remains after feasible plans, a GC note is required (management assesses at least **1 year from the day after the balance sheet date**).
- **Downstream accounting effects to check**:
  - **Deferred Tax Assets (DTA)**: Deteriorating earnings weaken recoverability evidence and can trigger partial or full write-downs.
  - **Debt classification**: Covenant breaches that remove the unconditional right to defer settlement at the reporting date can force long-term debt into current liabilities.
  - **Non-GC basis**: Liquidation/insolvency proceedings do not automatically mean non-GC basis; check whether operations can realistically continue.

## 3. Restatements & Auditor Changes
- **Restatements (訂正報告書)**: Always inspect `get_restatement_diff` to separate harmless clerical fixes from revenue/profit/net-asset restatements or J-SOX material weaknesses.
- **Auditor changes**: Distinguish routine rotation or fee/scale realignment from abrupt mid-term resignations or disagreements over accounting estimates.
