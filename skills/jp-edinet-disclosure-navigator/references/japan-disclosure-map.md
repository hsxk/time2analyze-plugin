# Japan Corporate Disclosure Map (EDINET, TDnet & Voluntary IR)

Distilled from Time2Analyze `/learn` modules (`edinet-guide`, `disclosure-document-types`, `quarterly-reporting`, `sustainability-disclosure`).

## 1. Three Disclosure Streams in Japan

| Stream | Legal Basis | Key Documents | Typical Timing & Assurance |
|---|---|---|---|
| **EDINET (FIEA Statutory)** | Financial Instruments and Exchange Act (金融商品取引法) | Annual Securities Report (有価証券報告書 / YuHo), Semi-Annual Report (半期報告書), Extraordinary Report (臨時報告書), Internal Control Report (内部統制報告書), Large Shareholding Report (大量保有報告書), Tender Offer filings (公開買付届出書等) | YuHo: within 3 months of FY end (statutory audit). Semi-Annual Report (H1): generally 45 days (60 days for specified business companies). Holder/bidder filings triggered by ownership/TOB events. |
| **TDnet (TSE Exchange Rules)** | Tokyo Stock Exchange listing rules | Earnings Release (決算短信 / Tanshin: FY + Q1/Q2/Q3), Timely Disclosure (適時開示), Corporate Governance Report | Tanshin is faster than YuHo and carries primary Q1/Q3 financial disclosures after the April 2024 abolition of statutory Q1/Q3 Quarterly Reports (interim review may be mandatory for specified triggers or voluntary). |
| **Voluntary IR** | Issuer discretion | Integrated Report, Sustainability Report, Investor Presentation, Fact Book | Timing and scope vary; check the assurance statement rather than assuming "voluntary = completely unaudited." |

*(Companies Act accounts and shareholder meeting notices form an additional statutory stream outside FIEA.)*

## 2. Where to Find What (Quick Lookup)

| Research Question | Primary Document / Section |
|---|---|
| Audited 3 statements, footnotes, segments, KAM, GC note | **Annual Securities Report (YuHo)** — Part 5 (Accounting) + Auditor's Report |
| Cross-shareholdings (policy & deemed holdings) | **YuHo** — Part 4 ("Status of Shareholdings" / 株式の保有状況) |
| Executive compensation & governance details | **YuHo** — Part 4 (Corporate Governance) + TSE Corporate Governance Report |
| Latest quarterly numbers & full-year guidance | **Tanshin (Earnings Release)** + **H1 Semi-Annual Report** |
| Shareholder meeting voting results / M&A / auditor changes | **Extraordinary Report (臨時報告書)** |
| Activist / 5%+ stake accumulation | **Large Shareholding Report / Change Report** (5-business-day ordinary lag) |
| Takeover bid terms & target board stance | **Tender Offer Registration Statement** + **Opinion Statement** |
| Material weaknesses in internal controls | **Internal Control Report (内部統制報告書 / J-SOX)** |
| Corrections to prior statutory numbers | **Amended Report (訂正報告書)** — always check `get_restatement_diff` |
