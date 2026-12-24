# Company Overview Deck Layout & Visual Specification

Distilled from Time2Analyze's production presentation engine (`edinet-ui/utils/company/companyProfileDeck.ts` and `companyPresentation.ts`) so decks produced by AI agents match the web product's institutional quality.

## 1. Slide Canvas & Grid Geometry

- **Aspect Ratio**: Widescreen 16:9 (`LAYOUT_WIDE`, `13.333 in × 7.5 in`).
- **Margins**: Left `0.55 in`, Right `0.55 in`, usable width `12.23 in`.
- **Header Band**: `y = 0.25 in` to `1.10 in` (chapter kicker in muted slate, bold slide title in navy, thin `0.75 pt` horizontal divider rule at `y = 1.12 in`).
- **Body Area**: `y = 1.24 in` to `6.99 in` (`h = 5.75 in`), arranged as a clean 2×2 panel grid (`gap = 0.18 in`, panel inset `0.16 in`):
  - `quarter`: half-width × half-height (`w = 6.025 in, h = 2.785 in`)
  - `wide`: full-width × half-height (`w = 12.23 in, h = 2.785 in`)
  - `tall`: half-width × full-height (`w = 6.025 in, h = 5.75 in`)
  - `full`: full-width × full-height (`w = 12.23 in, h = 5.75 in`)
- **Footer Band**: `y = 7.08 in` to `7.35 in` — left: concise source attribution (`Source: EDINET / SEC filings via Time2Analyze`); right: slide number `p / N`.
- **No Overflow Rule**: Tables never spill across slides. Cap rows at `<= 10` per table and font size at `8.5–9.5 pt` for dense tables, `10 pt` for body text.

## 2. Color Palette (Institutional Navy & Slate)

| Token | Hex | Usage |
|---|---|---|
| `navy` | `#102342` | Cover background, slide titles, table header fill |
| `ink` | `#111E34` | Primary body & table text |
| `blue` | `#234AAB` | Primary chart series, KPI accent bar, links |
| `teal` | `#00847D` | Secondary chart series (e.g. Operating Income / FCF) |
| `amber` | `#B47B2C` | Third series / highlight / warning badge |
| `plum` | `#8C5684` | Fourth series |
| `muted` | `#53647C` | Axis labels, kickers, footnotes, subtitles |
| `paper` | `#F2F5FA` | Panel / KPI card background fill |
| `lightBlue` | `#E8EFFC` | Highlighted total/latest row fill |
| `line` | `#D9E2EE` | Thin borders, gridlines, divider rules |
| `white` | `#FFFFFF` | Slide canvas background & text on dark headers |

## 3. Typography & East Asian Font Handling

- **English decks**: `Arial` (head & body).
- **Japanese decks**: `Meiryo` or `Yu Gothic` (Windows/Office) / `Hiragino Sans` (macOS) / `Noto Sans CJK JP` (Linux), with `Arial` for numerals/headings.
- **Chinese decks**: `Microsoft YaHei` / `PingFang SC` / `Noto Sans CJK SC`.
- **Hierarchy**:
  - Cover title: `28–32 pt` Bold
  - Slide title: `18–20 pt` Bold
  - Panel title: `11–12 pt` Bold
  - KPI big number: `20–24 pt` Bold (`tabular` alignment)
  - Body bullets: `10–11 pt` Regular (max 4 bullets per panel, <= 2 lines each)
  - Table cells: `8.5–9.5 pt` (right-align all numeric columns, left-align text labels)
  - Footnotes / sources: `7.5–8 pt` Muted

## 4. Chart & Number Formatting Rules

- **Native Editable Charts**: Prefer native PowerPoint charts (`pptxgenjs` `slide.addChart` or `python-pptx` `slide.shapes.add_chart`) over static bitmaps so analysts can edit data in PowerPoint.
- **Scale Selection**:
  - JPY >= 1 trillion: display in `億円` (`÷ 1e8`) or `JPY bn` (`÷ 1e9`) or `兆円` (`÷ 1e12`), stated once clearly in the chart/table subtitle.
  - USD >= 1 billion: display in `USD mn` (`÷ 1e6`) or `USD bn` (`÷ 1e9`).
- **Fractions vs Percentages**: MCP returns canonical ratios (`roe`, `operating_margin`, `equity_ratio`, `yoy_change`) as fractions (`0.112` = `11.2%`). Always multiply by 100 and format as `0.0%` when displaying percentages.
- **Missing Values**: Render `null` as `—` (em-dash), never `0` or `0.0%`.

## 5. Mandatory Data Integrity Disclosures

- Every deck must end with a **Sources & Omissions** slide listing:
  1. Cited filing descriptions, period end dates, and `https://time2analyze.com/documents/<id>` (`stable_url`) links.
  2. `Value basis: latest corrected statutory filings (not point-in-time)`.
  3. Any entries from `data.omissions` and `data.unauthorized_sections` in plain language (e.g., *"No single customer >= 10% of revenue was disclosed in the latest annual report"*).
  4. Any material `quality_flags` returned by the MCP envelope.
