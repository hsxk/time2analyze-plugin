# Japan TOB, 5% Rule & Cross-Shareholding Guardrails

Distilled from Time2Analyze `/learn` modules (`tob-large-shareholding`, `cross-shareholdings`, `takeover-governance`, `parent-subsidiary-listing`).

## 1. Tender Offer (TOB) Regime (Post-2026-05-01)

- **30% Mandatory TOB Threshold (effective 2026-05-01)**: Acquisitions that take aggregated ownership above **30%** generally fall within the mandatory tender-offer regime, **including covered on-market transactions** (it is no longer accurate to define mandatory TOBs as off-market only). Always check statutory exemptions and aggregation rules for live deals.
- **Two-Thirds Full-Purchase Obligation**: Where a TOB would result in an ownership ratio of **two-thirds (66.7%) or more**, the bidder is generally required to purchase all shares tendered (subject to statutory rules/exemptions).
- **Offer Period**: Typically **20–60 business days** (verify actual offer period, extensions, amendments, and competing bids in filings—never assume a fixed calendar schedule).
- **Core Filings**: Tender Offer Registration Statement (公開買付届出書, acquirer) + Opinion Statement (意見表明報告書, target) + Result Report (公開買付報告書).
- **TOB → Large Shareholding Trigger (FSA Q&A Q17)**: For TOB acquisitions, the reporting trigger for a large-shareholding filing is generally the **final day of the offer period** (ordinary 5-business-day deadline thereafter), not the launch announcement date.

## 2. Large Shareholding Report (5% Rule / 大量保有報告書)

- **Triggers**:
  - Initial report: Holding ratio exceeds **5%** (ordinary deadline: within **5 business days**).
  - Change report: Holding ratio changes by **1 percentage point or more**, or material changes occur (including certain purpose changes), within **5 business days**.
  - Special-report regime (特例報告): Qualifying financial institutions report on designated benchmark dates (+5 business days).
- **Not Real-Time**: Filings always reflect a statutory lag; never present a large-shareholding filing as today's live balance.
- **Holding Purpose Field**: Free-text statutory description—not a 3-option enum. `"重要提案行為等"` ("important proposals etc.") signals potential engagement on significant management matters, not guaranteed hostile action.
- **Revised Rules Effective 2026-05-01**:
  - Triggers up to `2026-04-30` use the legacy form; triggers on/after `2026-05-01` use the revised form.
  - **Joint holders (共同保有者)**: Actual coordination agreements and specified deemed-joint-holder relationships (e.g., company and representative, shared representatives, financing coupled with acquisition request) require aggregation. **Marriage alone no longer creates a deemed joint holding** under the revised rules.
  - **Cash-settled equity derivatives**: Certain long positions held with specified acquisition/proposal/voting-influence purposes can newly count toward the reporting ratio.

## 3. Cross-Shareholdings (政策保有株式) in Annual Reports (有価証券報告書 Part 4)

- **Individual Name Disclosure Threshold**:
  - Current regime: Specified investment shares (特定投資株式) exceeding **1% of stated capital**, or the **largest 60 names** if fewer than 60 exceed 1% (historical 2011 FSA guidance was 1% / top 30—check the reporting year before historical comparisons).
  - **Deemed holdings (みなし保有株式)**: Shares contributed to a retirement benefit trust where the issuer retains voting-direction power. Off-balance-sheet, but disclosed name-by-name under the same threshold.
  - **Unlisted cross-shareholdings**: Aggregate count and carrying amount only (no individual names required).
- **Post-2025-03-31 Reclassification Rule**: For fiscal years ending on or after **March 31, 2025**, shares reclassified from policy holdings to pure investment during the current or preceding four fiscal years (and still held at year-end) require additional name-level disclosure. **Reclassification is not a sale.**
- **Analytical Pitfalls**:
  1. **ROE Fallacy**: Policy holdings / Net Assets (e.g., 20%) is a **capital exposure indicator**, not a 20% ROE reduction. Selling shares at carrying value and holding cash leaves Net Assets unchanged; evaluate proceeds use (buybacks, dividends, reinvestment) and tax separately.
  2. **QoE Distortion**: Under J-GAAP, unwinding cross-shareholdings can create one-off extraordinary or non-operating disposal gains. Reconcile the securities note, disposal gain/loss, and cash flow statement before assessing recurring earnings.
  3. **Reciprocal Holdings (持ち合い)**: Check the "whether the counterparty holds the filing company's shares" column as a signal of stable-shareholder alignment, then verify against actual shareholder meeting voting results (臨時報告書).

## Sources & Review Status
- Last verified: 2026-12-05 — 2026-05-01 application date of the revised TOB and large-shareholding regimes; removal of spouses from deemed joint holders; addition of interlocking-director and financing relationships; cash-settled derivative coverage.
- FSA staff commentary (週刊経営財務 No. 3725, 2025-10-27): https://www.fsa.go.jp/frtc/kikou/2025/20251027_keieizaimu.pdf
- Daiwa Institute of Research summary (2025-10-07): https://www.dir.co.jp/report/research/law-research/securities/20251007_025340.html
- Other items (cross-shareholding name thresholds, FSA Q&A references) have not yet been re-checked in this pass.
