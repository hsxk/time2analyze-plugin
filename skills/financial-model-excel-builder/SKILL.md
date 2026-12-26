---
name: financial-model-excel-builder
description: "Build live-formula DCF, WACC, EV-to-Equity bridge, 2D sensitivity, and comparable companies Excel workbooks (.xlsx) for Japanese EDINET and US SEC companies using `get_valuation_model_pack` from the time2analyze-edinet MCP server. Use when the user asks to create an Excel financial model, DCF workbook, valuation workpaper, or comps spreadsheet. Triggers (JA/ZH/EN): 財務モデルExcel, DCFエクセル, バリュエーションシート, 生成财务模型Excel, DCF估值表, Excel建模, 估值底稿, financial model excel, dcf workbook, comps xlsx."
---

# Live-Formula Financial Model Excel Builder (JP EDINET & US SEC)

Construct transparent, audit-ready, **100% live-formula** `.xlsx` valuation workbooks using `get_valuation_model_pack` and the modeling standard in `references/excel-model-spec.md`.

## Core Guardrails (always apply)

Apply these guardrails on every run:

- Always resolve the target and every peer first with `resolve_entities`, then pass canonical IDs (`edinet_code` or `sec:<10-digit CIK>`) to `get_valuation_model_pack`. Stop and ask the user to confirm on `ambiguous_entity`.
- **Never hardcode calculated outputs**: every subtotal, margin, UFCF, discount factor, terminal value, EV, equity value, sensitivity cell, and multiple in the `.xlsx` must be a live Excel formula.
- **Never treat missing inputs as zero**: inputs that filings cannot provide (such as `terminal_growth`, `normalized_cash_tax_rate`, `diluted_shares` if absent, or JP/US equity share prices and market caps listed in `data.analyst_inputs_required`) must stay **blank, unlocked input cells** (formatted with light-blue input shading) and be counted on the `Checks` sheet—never defaulted to `0`.
- **Never mix currencies or periods silently**: if `ev_to_equity_bridge.period_mismatch_warning` is true, display both `balance_sheet_date` and `flow_period_end` prominently on `Bridge` and `Checks`.
- **Mandatory non-positive EBITDA, WACC <= g, and error guards**: wrap calculated formulas in `IFERROR(..., "")` so blank inputs, zero/null share prices, `WACC <= g` sensitivity cells, or missing debt/beta inputs never render `#DIV/0!`, `#VALUE!`, or `#REF!`. On `PeerComps`, blank `EV/EBITDA` whenever `EBITDA <= 0` and `P/E` whenever `Net Income <= 0`, and copy `exclusion_reason` to the Notes column. On `WACC`, allow `0%` target debt weight to resolve cleanly to Cost of Equity even when observed `Kd` is blank.
- Cite `stable_url` filing links on the `Sources` sheet; equity share prices (JP & US) and market caps are disabled on the public MCP and must be user-supplied—never fabricate share prices, market caps, or analyst consensus.

## Required Tool Workflow

1. **Resolve entities**:
   - Call `resolve_entities` for the target company and any requested peer companies (up to 8 peers).
2. **Pull the valuation model pack in one call**:
   - Call `get_valuation_model_pack` with `edinet_code`, optional `peer_codes`, `periods=5` (3–10), optional `as_of` (`YYYY-MM-DD`), optional `target_currency` (`JPY` / `USD`), and `language`.
   - Inspect `data.dcf_seeds`, `data.ev_to_equity_bridge`, `data.wacc_market_inputs`, `data.analyst_inputs_required`, `data.peer_comps`, `quality_flags`, and `sources`.
3. **Check analyst-required inputs**:
   - If the user provided `terminal_growth`, `tax_rate`, or JP share prices in their prompt, populate them in `Assumptions` / `PeerComps` and label their source as `User-supplied`.
   - Otherwise, leave those cells **blank and unlocked** so the analyst can fill them in Excel and watch the live formulas recalculate cleanly.
4. **Generate the `.xlsx` workbook locally**:
   - Read `references/excel-model-spec.md` before customizing any formula or sheet layout.
   - Prefer the bundled deterministic renderer `scripts/render_valuation_xlsx.py` (`python3 scripts/render_valuation_xlsx.py <model_pack.json> <output.xlsx>`, requires `openpyxl`) to produce the complete 9-sheet live-formula workbook cleanly, then apply any user-supplied analyst overrides (`terminal_growth`, `tax_rate`, or JP share prices) directly into the unlocked input cells.

## Standard Multi-Sheet Architecture (9 Sheets)

1. **`Assumptions`**: All model drivers (history-seeded values from `dcf_seeds` with `history_basis` notes + blank unlocked analyst slots from `analyst_inputs_required`), currency, scale divisor, and valuation date.
2. **`Historical`**: 3–10 year aligned historical table from `data.historical_drivers` (Revenue, EBIT, D&A, EBITDA, OCF, FCF, Implied CapEx, NWC, Interest Expense, Cash, Total Debt, Equity, EPS) with live historical margin/growth formulas.
3. **`WACC`**: CAPM Cost of Equity (`Rf + Beta * ERP`), observed pre-tax cost of debt (`observed_pre_tax_cost_of_debt`), tax shield, target D/E weights, and live `WACC` formula.
4. **`DCF`**: 5-year explicit forecast (`Revenue -> EBIT -> NOPAT -> +D&A -> -CapEx -> -ΔNWC -> UFCF`), end-of-year discount factors (`1 / (1 + WACC)^t`), normalized terminal year (`UFCF_T * (1 + g) / (WACC - g)`), PV of explicit cash flows, PV of terminal value, and Enterprise Value. Wrap dependent cells in `IF(ISBLANK(...), "", ...)` so blank required inputs stay blank rather than evaluating to `0` or `#DIV/0!`.
5. **`Bridge`**: Enterprise Value → `+ Cash & Equivalents` → `- Total Debt` → `- Non-Controlling Interest` → `- Preferred Stock` → `+ Non-Operating Investments` → `Equity Value` → `÷ Diluted Shares` → `Implied Value per Share`, with explicit per-item `period_end` column.
6. **`Sensitivity`**: 5×5 live-formula 2D matrix of Implied EV (and Equity Value) across `WACC` offsets (`-1.0%, -0.5%, 0%, +0.5%, +1.0%`) vs `Terminal Growth` offsets (`-0.50%, -0.25%, 0%, +0.25%, +0.50%`), guarding `WACC <= g` with `""`.
7. **`PeerComps`**: Target and peer rows from `data.peer_comps.peers`, accounting standard, currency, period end, Revenue, EBITDA, Net Income, Market Cap (blank analyst input — equity prices disabled on public MCP), Net Debt, EV, `EV/EBITDA`, `P/E`, median/mean summary rows (`MEDIAN`/`AVERAGE` ignoring blanks), and `Exclusion Notes`.
8. **`Checks`**: Live audit formulas counting: (a) blank required analyst inputs, (b) `Terminal Growth >= WACC` violations, (c) period mismatch flag (`BS date != FY end`), (d) non-positive EBITDA peer exclusions, and (e) any `#REF!` / `#DIV/0!` / `#VALUE!` error check.
9. **`Sources`**: Full table of cited filings (`stable_url`), `value_basis: latest_corrected`, `quality_flags`, and `omissions`.

## Verification Checklist (Mandatory)

- Every computed cell contains an Excel formula starting with `=`.
- Color convention applied consistently: **Blue (`#0000FF`)** for hardcoded inputs, **Black (`#000000`)** for same-sheet formulas, **Green (`#008000`)** for cross-sheet links.
- Blank required inputs remain truly empty (`None`), never `0`, and `Checks` displays the exact count of remaining blank required inputs.
- No fabricated JP share prices, market caps, or analyst consensus anywhere in the workbook.
