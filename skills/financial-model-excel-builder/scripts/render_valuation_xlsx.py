#!/usr/bin/env python3
"""Deterministic 100% live-formula Excel renderer for `get_valuation_model_pack`.

Usage:
    python3 render_valuation_xlsx.py <model_pack.json> <output.xlsx>

Requires:
    pip install openpyxl
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# IB color conventions (aligned with edinet-ui dcfWorkpaper.ts)
F_TITLE = Font(name="Arial", size=13, bold=True, color="FFFFFF")
F_HDR = Font(name="Arial", size=10, bold=True, color="FFFFFF")
F_SEC = Font(name="Arial", size=10, bold=True, color="102342")
F_INPUT = Font(name="Arial", size=10, color="0000FF")
F_FORMULA = Font(name="Arial", size=10, color="000000")
F_FORMULA_BOLD = Font(name="Arial", size=10, bold=True, color="000000")
F_LINK = Font(name="Arial", size=10, color="008000")
F_LINK_BOLD = Font(name="Arial", size=10, bold=True, color="008000")
F_WARN = Font(name="Arial", size=10, bold=True, color="B91C1C")
F_MUTED = Font(name="Arial", size=9, italic=True, color="53647C")

FILL_NAVY = PatternFill("solid", fgColor="102342")
FILL_INPUT = PatternFill("solid", fgColor="E8EFFC")
FILL_TOTAL = PatternFill("solid", fgColor="F2F5FA")
FILL_WARN = PatternFill("solid", fgColor="FEE2E2")

THIN_SIDE = Side(style="thin", color="D9E2EE")
DOUBLE_BOTTOM = Side(style="double", color="102342")
TOP_THIN = Side(style="thin", color="102342")
BORDER_BOX = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_TOTAL = Border(top=TOP_THIN, bottom=DOUBLE_BOTTOM)

FMT_CURR = '#,##0.0;(#,##0.0);"-"'
FMT_PRICE_JPY = "#,##0"
FMT_PRICE_DEC = "#,##0.00"
FMT_PCT = "0.0%"
FMT_PCT2 = "0.00%"
FMT_MULT = '0.0"x"'
FMT_BETA = "0.00"
FMT_INT = "#,##0"


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _safe_number(val: Any) -> float | None:
    return float(val) if _is_finite_number(val) else None


def _safe_positive(val: Any) -> float | None:
    return float(val) if _is_finite_number(val) and float(val) > 0 else None


def _safe_scaled(val: Any, divisor: float) -> float | None:
    if not _is_finite_number(val) or not divisor:
        return None
    scaled = float(val) / divisor
    return scaled if math.isfinite(scaled) else None


def _extract_value(obj: Any) -> Any:
    return obj.get("value") if isinstance(obj, dict) else obj


def _extract_period_end(obj: Any, fallback: str = "—") -> str:
    if isinstance(obj, dict):
        return str(obj.get("period_end") or fallback)
    return fallback


def _setup_sheet(ws: Any, title: str, subtitle: str) -> None:
    ws.views.sheetView[0].showGridLines = False
    ws.freeze_panes = "A5"
    ws.merge_cells("A1:H1")
    ws["A1"] = title
    ws["A1"].font = F_TITLE
    ws["A1"].fill = FILL_NAVY
    ws["A1"].alignment = Alignment(vertical="center", indent=1)
    ws.row_dimensions[1].height = 26
    ws["A2"] = subtitle
    ws["A2"].font = F_MUTED
    ws.row_dimensions[2].height = 18


def _autofit(ws: Any) -> None:
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        max_len = 10
        for cell in col:
            if cell.row <= 2:
                continue
            txt = str(cell.value or "")
            if txt.startswith("="):
                max_len = max(max_len, 14)
            else:
                max_len = max(max_len, min(len(txt) + 3, 44))
        ws.column_dimensions[letter].width = max_len


def _scale(currency: str, values: list[Any]) -> tuple[float, str]:
    nums = [abs(float(v)) for v in values if _is_finite_number(v)]
    peak = max(nums) if nums else 0.0
    if currency == "JPY":
        return (1e9, "JPY bn") if peak >= 1e11 else (1e6, "JPY mn")
    return (1e9, f"{currency} bn") if peak >= 1e9 else (1e6, f"{currency} mn")


def render_valuation_workbook(payload: dict[str, Any], output_path: pathlib.Path) -> None:
    data = payload.get("data") if isinstance(payload.get("data"), dict) else payload
    sources = payload.get("sources") or []
    quality_flags = payload.get("quality_flags") or []

    target = data.get("target") or {}
    name = str(target.get("name") or target.get("canonical_id") or "Target")
    market = str(target.get("market") or "JP")
    currency = str(target.get("currency") or ("USD" if market == "US" else "JPY"))
    acct_std = str(target.get("accounting_standard") or "—")

    hist = data.get("historical_drivers") if isinstance(data.get("historical_drivers"), dict) else {}
    periods = [str(p) for p in (hist.get("periods") or []) if p is not None]
    series = hist.get("series") if isinstance(hist.get("series"), dict) else {}
    seeds = data.get("dcf_seeds") if isinstance(data.get("dcf_seeds"), dict) else {}
    bridge = data.get("ev_to_equity_bridge") if isinstance(data.get("ev_to_equity_bridge"), dict) else {}
    wacc_mkt = data.get("wacc_market_inputs") if isinstance(data.get("wacc_market_inputs"), dict) else {}
    peer_comps = data.get("peer_comps") if isinstance(data.get("peer_comps"), dict) else {}
    peers = [p for p in (peer_comps.get("peers") or []) if isinstance(p, dict)]
    omissions = [o for o in (data.get("omissions") or []) if isinstance(o, dict)]

    scale_probe: list[Any] = []
    for k in ("net_sales", "operating_income", "ebitda", "cash_and_equivalents", "total_debt"):
        scale_probe.extend(series.get(k) or [])
    divisor, unit_lbl = _scale(currency, scale_probe)
    rev_list = [float(v) for v in (series.get("net_sales") or []) if _is_finite_number(v)]
    base_rev_scaled = _safe_scaled(rev_list[-1], divisor) if rev_list else None
    price_fmt = FMT_PRICE_JPY if currency == "JPY" else FMT_PRICE_DEC

    raw_eq_price = wacc_mkt.get("latest_equity_price")
    share_price_val = _safe_positive(
        raw_eq_price.get("close") if isinstance(raw_eq_price, dict) else raw_eq_price
    )

    wb = Workbook()

    # ── 1. Assumptions ──────────────────────────────────────────────────────
    ws_a = wb.active
    ws_a.title = "Assumptions"
    _setup_sheet(
        ws_a,
        f"{name} — Valuation Assumptions",
        f"Market: {market} | Standard: {acct_std} | Scale: {unit_lbl} | Blue = Input, Black = Formula, Green = Link",
    )
    headers_a = ["Parameter", "Value", "Source / Basis", "Status"]
    for i, h in enumerate(headers_a, 1):
        c = ws_a.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY

    # Fixed row indices so downstream sheets can reference exact cells cleanly
    rev_growth_seed = _safe_number(seeds.get("revenue_growth_cagr"))
    ebit_margin_seed = _safe_number(seeds.get("ebit_margin_median"))
    da_margin_seed = _safe_number(seeds.get("da_margin_median"))
    capex_margin_seed = _safe_number(seeds.get("capex_margin_median"))
    nwc_margin_seed = _safe_number(seeds.get("nwc_margin_median"))

    a_rows = [
        # (row, label, value, fmt, basis, is_analyst_blank)
        (5, f"Base Year Revenue ({unit_lbl})", base_rev_scaled, FMT_CURR, f"Latest FY ({target.get('latest_fy_end') or '—'})", base_rev_scaled is None),
        (6, "Forecast Revenue Growth", rev_growth_seed, FMT_PCT2, seeds.get("growth_basis") or "Analyst input required", rev_growth_seed is None),
        (7, "Forecast EBIT Margin", ebit_margin_seed, FMT_PCT2, seeds.get("history_basis") or "Analyst input required", ebit_margin_seed is None),
        (8, "Forecast D&A % of Revenue", da_margin_seed, FMT_PCT2, seeds.get("history_basis") or "Analyst input required", da_margin_seed is None),
        (9, "Forecast CapEx % of Revenue", capex_margin_seed, FMT_PCT2, seeds.get("capex_basis") or "Analyst input required (left blank)", capex_margin_seed is None),
        (10, "Forecast ΔNWC % of ΔRevenue", nwc_margin_seed, FMT_PCT2, seeds.get("nwc_basis") or "Analyst input required (left blank)", nwc_margin_seed is None),
        (11, "Normalized Cash Tax Rate", None, FMT_PCT2, "Analyst input required (never defaulted to 0)", True),
        (12, "Terminal Growth Rate (g)", None, FMT_PCT2, "Analyst input required (must be < WACC)", True),
        (13, "WACC (linked from WACC sheet)", "=WACC!B13", FMT_PCT2, "Live CAPM + observed debt cost", False),
        (14, f"Target Market Share Price ({currency}, optional)", share_price_val, price_fmt, "User-supplied input required (equity prices disabled on public MCP)", share_price_val is None),
    ]
    for r, lbl, val, fmt, basis, is_blank in a_rows:
        ws_a.cell(r, 1, lbl).font = F_FORMULA
        vc = ws_a.cell(r, 2, val)
        vc.number_format = fmt
        if isinstance(val, str) and val.startswith("="):
            vc.font = F_LINK_BOLD
        else:
            vc.font = F_INPUT
            if is_blank or val is None:
                vc.fill = FILL_INPUT
                vc.border = BORDER_BOX
        ws_a.cell(r, 3, basis).font = F_MUTED
        st = ws_a.cell(r, 4, f'=IFERROR(IF(ISNUMBER(B{r}),"OK","BLANK INPUT"),"ERROR")')
        st.font = F_FORMULA

    ws_a.cell(16, 1, "DCF Model Readiness Flag").font = F_SEC
    ready_cell = ws_a.cell(
        16,
        2,
        "=IFERROR(AND(ISNUMBER(B5),B5>0,ISNUMBER(B6),ISNUMBER(B7),ISNUMBER(B8),ISNUMBER(B9),ISNUMBER(B10),ISNUMBER(B11),ISNUMBER(B12),ISNUMBER(B13),B13>0,B13>B12),FALSE)",
    )
    ready_cell.font = F_FORMULA_BOLD
    ready_cell.fill = FILL_TOTAL

    # ── 2. Historical ───────────────────────────────────────────────────────
    ws_h = wb.create_sheet("Historical")
    _setup_sheet(ws_h, f"{name} — Historical Financial Drivers ({unit_lbl})", "Latest-corrected annual filings")
    ws_h.cell(4, 1, f"Line Item ({unit_lbl})").font = F_HDR
    ws_h.cell(4, 1).fill = FILL_NAVY
    for idx, p in enumerate(periods, start=2):
        c = ws_h.cell(4, idx, p)
        c.font = F_HDR
        c.fill = FILL_NAVY
        c.alignment = Alignment(horizontal="right")

    hist_rows: list[tuple[str, tuple[str, ...]]] = [
        ("Net Sales / Revenue", ("net_sales",)),
        ("Operating Income (EBIT)", ("operating_income",)),
        ("Depreciation & Amortization", ("depreciation_and_amortization", "depreciation")),
        ("EBITDA", ("ebitda",)),
        ("Operating Cash Flow", ("operating_cf",)),
        ("Free Cash Flow", ("fcf",)),
        ("Interest Expense", ("interest_expense",)),
        ("Cash & Equivalents", ("cash_and_equivalents",)),
        ("Total Debt", ("total_debt",)),
        ("Current Assets", ("current_assets",)),
        ("Current Liabilities", ("current_liabilities",)),
        ("Equity", ("equity",)),
    ]
    for r_offset, (lbl, keys) in enumerate(hist_rows, start=5):
        ws_h.cell(r_offset, 1, lbl).font = F_FORMULA
        vals: list[Any] = []
        for k in keys:
            candidate = series.get(k)
            if isinstance(candidate, list) and candidate:
                vals = candidate
                break
        for idx in range(len(periods)):
            col_l = get_column_letter(idx + 2)
            raw = vals[idx] if idx < len(vals) else None
            scaled = _safe_scaled(raw, divisor)
            if lbl == "EBITDA" and scaled is None:
                c = ws_h.cell(
                    r_offset,
                    idx + 2,
                    f'=IFERROR(IF(AND(ISNUMBER({col_l}6),ISNUMBER({col_l}7)),{col_l}6+{col_l}7,""),"")',
                )
                c.font = F_FORMULA
            else:
                c = ws_h.cell(r_offset, idx + 2, scaled)
                c.font = F_INPUT
            c.number_format = FMT_CURR

    # Live historical ratio formulas
    ratio_start = 5 + len(hist_rows) + 1
    ws_h.cell(ratio_start, 1, "EBIT Margin (%)").font = F_FORMULA_BOLD
    ws_h.cell(ratio_start + 1, 1, "EBITDA Margin (%)").font = F_FORMULA_BOLD
    ws_h.cell(ratio_start + 2, 1, "Implied CapEx (OCF - FCF)").font = F_FORMULA_BOLD
    for idx in range(len(periods)):
        col_l = get_column_letter(idx + 2)
        c_om = ws_h.cell(
            ratio_start,
            idx + 2,
            f'=IFERROR(IF(OR(NOT(ISNUMBER({col_l}5)),{col_l}5=0,NOT(ISNUMBER({col_l}6))),"",{col_l}6/{col_l}5),"")',
        )
        c_om.font = F_FORMULA
        c_om.number_format = FMT_PCT
        c_em = ws_h.cell(
            ratio_start + 1,
            idx + 2,
            f'=IFERROR(IF(OR(NOT(ISNUMBER({col_l}5)),{col_l}5=0,NOT(ISNUMBER({col_l}8))),"",{col_l}8/{col_l}5),"")',
        )
        c_em.font = F_FORMULA
        c_em.number_format = FMT_PCT
        c_cx = ws_h.cell(
            ratio_start + 2,
            idx + 2,
            f'=IFERROR(IF(OR(NOT(ISNUMBER({col_l}9)),NOT(ISNUMBER({col_l}10))),"",{col_l}9-{col_l}10),"")',
        )
        c_cx.font = F_FORMULA
        c_cx.number_format = FMT_CURR

    # ── 3. WACC ─────────────────────────────────────────────────────────────
    ws_w = wb.create_sheet("WACC")
    _setup_sheet(ws_w, f"{name} — Practical WACC Build-Up", "Official JGB/UST curve, Damodaran ERP & bottom-up beta")
    for i, h in enumerate(["Component", "Value", "Notes"], 1):
        c = ws_w.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY

    wacc_rows = [
        (5, "Risk-Free Rate (10Y Sovereign)", _safe_number(wacc_mkt.get("risk_free_10y")), FMT_PCT2, "Official MOF JGB / US Treasury"),
        (6, "Equity Risk Premium (ERP)", _safe_number(wacc_mkt.get("equity_risk_premium")), FMT_PCT2, "Damodaran country ERP"),
        (7, "Bottom-Up Levered Beta", _safe_number(wacc_mkt.get("bottom_up_levered_beta")), FMT_BETA, "Industry bottom-up beta"),
        (8, "Cost of Equity (Ke = Rf + β × ERP)", '=IFERROR(IF(AND(ISNUMBER(B5),ISNUMBER(B6),ISNUMBER(B7)),B5+B7*B6,""),"")', FMT_PCT2, "Live CAPM formula"),
        (9, "Pre-Tax Cost of Debt (Kd)", _safe_number(wacc_mkt.get("observed_pre_tax_cost_of_debt")), FMT_PCT2, "Observed Interest / Avg Debt"),
        (10, "After-Tax Cost of Debt", '=IFERROR(IF(AND(ISNUMBER(B9),ISNUMBER(Assumptions!B11)),B9*(1-Assumptions!B11),""),"")', FMT_PCT2, "Uses Assumptions tax rate"),
        (11, "Target Debt Weight (D / (D+E))", None, FMT_PCT2, "Analyst input required (e.g. 0.25; enter 0 if debt-free)"),
        (12, "Target Equity Weight (E / (D+E))", '=IFERROR(IF(AND(ISNUMBER(B11),B11>=0,B11<=1),1-B11,""),"")', FMT_PCT2, "1 - Debt Weight"),
        (13, "Weighted Average Cost of Capital (WACC)", '=IFERROR(IF(AND(ISNUMBER(B8),ISNUMBER(B11),B11=0),B8,IF(AND(ISNUMBER(B8),ISNUMBER(B10),ISNUMBER(B11),ISNUMBER(B12)),B8*B12+B10*B11,"")),"")', FMT_PCT2, "Live WACC output (handles 0% debt weight)"),
    ]
    for r, lbl, val, fmt, note in wacc_rows:
        ws_w.cell(r, 1, lbl).font = F_FORMULA_BOLD if r in (8, 13) else F_FORMULA
        vc = ws_w.cell(r, 2, val)
        vc.number_format = fmt
        if isinstance(val, str) and val.startswith("="):
            vc.font = F_FORMULA_BOLD if r in (8, 13) else F_FORMULA
            if r == 13:
                vc.fill = FILL_TOTAL
                vc.border = BORDER_TOTAL
        else:
            vc.font = F_INPUT
            if val is None:
                vc.fill = FILL_INPUT
                vc.border = BORDER_BOX
        ws_w.cell(r, 3, note).font = F_MUTED

    # ── 4. DCF ──────────────────────────────────────────────────────────────
    ws_d = wb.create_sheet("DCF")
    _setup_sheet(ws_d, f"{name} — 5-Year DCF Valuation ({unit_lbl})", "End-of-year discounting, normalized terminal year")
    d_headers = ["Line Item", "Base", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "Terminal"]
    for i, h in enumerate(d_headers, 1):
        c = ws_d.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY
        if i > 1:
            c.alignment = Alignment(horizontal="right")

    dcf_labels = [
        (5, "Revenue"),
        (6, "EBIT"),
        (7, "Taxes on EBIT"),
        (8, "NOPAT"),
        (9, "(+) D&A"),
        (10, "(-) CapEx"),
        (11, "(-) Change in NWC"),
        (12, "Unlevered Free Cash Flow (UFCF)"),
        (13, "Discount Period (Years)"),
        (14, "Discount Factor"),
        (15, "Present Value of UFCF"),
    ]
    for r, lbl in dcf_labels:
        ws_d.cell(r, 1, lbl).font = F_FORMULA_BOLD if r in (12, 15) else F_FORMULA

    # Base year revenue link (Col B)
    c_base = ws_d.cell(5, 2, '=IFERROR(IF(ISNUMBER(Assumptions!B5),Assumptions!B5,""),"")')
    c_base.font = F_LINK
    c_base.number_format = FMT_CURR

    ready = "Assumptions!$B$16"
    for yr in range(1, 6):
        col = yr + 2  # C=3 .. G=7
        cl = get_column_letter(col)
        prev_cl = get_column_letter(col - 1)
        ws_d.cell(5, col, f'=IFERROR(IF({ready},{prev_cl}5*(1+Assumptions!$B$6),""),"")').number_format = FMT_CURR
        ws_d.cell(6, col, f'=IFERROR(IF({ready},{cl}5*Assumptions!$B$7,""),"")').number_format = FMT_CURR
        ws_d.cell(7, col, f'=IFERROR(IF({ready},{cl}6*Assumptions!$B$11,""),"")').number_format = FMT_CURR
        ws_d.cell(8, col, f'=IFERROR(IF({ready},{cl}6-{cl}7,""),"")').number_format = FMT_CURR
        ws_d.cell(9, col, f'=IFERROR(IF({ready},{cl}5*Assumptions!$B$8,""),"")').number_format = FMT_CURR
        ws_d.cell(10, col, f'=IFERROR(IF({ready},{cl}5*Assumptions!$B$9,""),"")').number_format = FMT_CURR
        ws_d.cell(11, col, f'=IFERROR(IF({ready},({cl}5-{prev_cl}5)*Assumptions!$B$10,""),"")').number_format = FMT_CURR
        ws_d.cell(12, col, f'=IFERROR(IF({ready},{cl}8+{cl}9-{cl}10-{cl}11,""),"")').number_format = FMT_CURR
        ws_d.cell(13, col, yr).number_format = FMT_INT
        ws_d.cell(14, col, f'=IFERROR(IF(AND({ready},Assumptions!$B$13>-1),1/((1+Assumptions!$B$13)^{cl}13),""),"")').number_format = "0.0000"
        ws_d.cell(15, col, f'=IFERROR(IF({ready},{cl}12*{cl}14,""),"")').number_format = FMT_CURR
        for r in range(5, 16):
            ws_d.cell(r, col).font = F_FORMULA_BOLD if r in (12, 15) else F_FORMULA

    # Terminal Year (Col H = 8)
    ws_d.cell(12, 8, f'=IFERROR(IF({ready},G12*(1+Assumptions!$B$12),""),"")').number_format = FMT_CURR
    ws_d.cell(12, 8).font = F_FORMULA_BOLD

    # Summary block
    summary_dcf = [
        (17, "PV of Explicit UFCF (Years 1–5)", f'=IFERROR(IF({ready},SUM(C15:G15),""),"")'),
        (18, "Terminal Value (Gordon Growth)", f'=IFERROR(IF(AND({ready},Assumptions!$B$13>Assumptions!$B$12),H12/(Assumptions!$B$13-Assumptions!$B$12),""),"")'),
        (19, "PV of Terminal Value", f'=IFERROR(IF(AND({ready},ISNUMBER(B18),ISNUMBER(G14)),B18*G14,""),"")'),
        (20, f"Implied Enterprise Value ({unit_lbl})", f'=IFERROR(IF(AND({ready},ISNUMBER(B17),ISNUMBER(B19)),B17+B19,""),"")'),
    ]
    for r, lbl, formula in summary_dcf:
        ws_d.cell(r, 1, lbl).font = F_FORMULA_BOLD if r == 20 else F_FORMULA
        vc = ws_d.cell(r, 2, formula)
        vc.font = F_FORMULA_BOLD if r == 20 else F_FORMULA
        vc.number_format = FMT_CURR
        if r == 20:
            vc.fill = FILL_TOTAL
            vc.border = BORDER_TOTAL

    # ── 5. Bridge ───────────────────────────────────────────────────────────
    ws_b = wb.create_sheet("Bridge")
    mismatch = bool(bridge.get("period_mismatch_warning"))
    _setup_sheet(
        ws_b,
        f"{name} — Enterprise Value to Equity Value Bridge ({unit_lbl})",
        f"BS Date: {bridge.get('balance_sheet_date') or '—'} | Flow FY End: {bridge.get('flow_period_end') or '—'}"
        + ("  [WARNING: PERIOD MISMATCH]" if mismatch else ""),
    )
    for i, h in enumerate(["Bridge Component", f"Amount ({unit_lbl})", "Period End", "Notes"], 1):
        c = ws_b.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY

    cash_obj = bridge.get("cash_and_equivalents")
    debt_obj = bridge.get("total_debt")
    shares_obj = bridge.get("diluted_shares")
    cash_v = _safe_number(_extract_value(cash_obj))
    debt_v = _safe_number(_extract_value(debt_obj))
    shares_mn = _safe_positive(_extract_value(shares_obj))
    shares_mn_val = (shares_mn / 1e6) if shares_mn is not None else None
    per_share_mult = divisor / 1e6

    bridge_rows = [
        (5, "Implied Enterprise Value", '=IFERROR(IF(ISNUMBER(DCF!B20),DCF!B20,""),"")', FMT_CURR, "Model", "Linked from DCF sheet", False),
        (6, "(+) Cash & Equivalents", _safe_scaled(cash_v, divisor), FMT_CURR, _extract_period_end(cash_obj), "Disclosed balance sheet", cash_v is None),
        (7, "(-) Total Debt", _safe_scaled(debt_v, divisor), FMT_CURR, _extract_period_end(debt_obj), "Disclosed balance sheet", debt_v is None),
        (8, "(-) Non-Controlling Interest", None, FMT_CURR, "Verify", "Analyst input from BS filing", True),
        (9, "(-) Preferred Stock", None, FMT_CURR, "Verify", "Analyst input from BS filing", True),
        (10, "(+) Non-Operating Investments", None, FMT_CURR, "Verify", "Analyst input (avoid double-counting)", True),
        (11, f"Implied Equity Value ({unit_lbl})", '=IFERROR(IF(ISNUMBER(B5),B5+N(B6)-N(B7)-N(B8)-N(B9)+N(B10),""),"")', FMT_CURR, "Model", "EV + Cash - Debt - NCI - Pref + Non-Op", False),
        (12, "Diluted Shares Outstanding (mn)", shares_mn_val, FMT_CURR, _extract_period_end(shares_obj, "Verify"), "Analyst input required (must be > 0)", shares_mn_val is None),
        (13, f"Implied Value per Share ({currency})", f'=IFERROR(IF(AND(ISNUMBER(B11),ISNUMBER(B12),B12>0),B11*{per_share_mult:g}/B12,""),"")', price_fmt, "Model", "Equity Value / Diluted Shares", False),
        (14, f"Target Market Share Price ({currency})", '=IFERROR(IF(AND(ISNUMBER(Assumptions!B14),Assumptions!B14>0),Assumptions!B14,""),"")', price_fmt, "User input", "Linked from Assumptions (blank if not supplied)", False),
        (15, "Implied Upside / (Downside)", '=IFERROR(IF(AND(ISNUMBER(B13),ISNUMBER(B14),B14>0),B13/B14-1,""),"")', FMT_PCT, "Model", "Implied Value per Share / Market Price - 1", False),
    ]
    for r, lbl, val, fmt, pe, note, is_blank in bridge_rows:
        ws_b.cell(r, 1, lbl).font = F_FORMULA_BOLD if r in (5, 11, 13, 15) else F_FORMULA
        vc = ws_b.cell(r, 2, val)
        vc.number_format = fmt
        if isinstance(val, str) and val.startswith("="):
            vc.font = F_LINK_BOLD if r in (5, 14) else (F_FORMULA_BOLD if r in (11, 13, 15) else F_FORMULA)
            if r in (11, 13):
                vc.fill = FILL_TOTAL
                vc.border = BORDER_TOTAL
        else:
            vc.font = F_INPUT
            if is_blank:
                vc.fill = FILL_INPUT
                vc.border = BORDER_BOX
        ws_b.cell(r, 3, pe).font = F_MUTED
        ws_b.cell(r, 4, note).font = F_MUTED

    # ── 6. Sensitivity ──────────────────────────────────────────────────────
    ws_s = wb.create_sheet("Sensitivity")
    _setup_sheet(ws_s, f"{name} — 2D DCF Sensitivity Matrix (Enterprise Value, {unit_lbl})", "Rows: WACC (±1.00%) | Columns: Terminal Growth (±0.50%) | Cells with WACC <= g are blanked")
    g_steps = [-0.005, -0.0025, 0.0, 0.0025, 0.005]
    w_steps = [-0.01, -0.005, 0.0, 0.005, 0.01]

    ws_s.cell(4, 1, "WACC \\ Terminal g").font = F_HDR
    ws_s.cell(4, 1).fill = FILL_NAVY
    for idx, gs in enumerate(g_steps, start=2):
        c = ws_s.cell(4, idx, f'=IFERROR(IF(ISNUMBER(Assumptions!$B$12),Assumptions!$B$12+({gs}),""),"")')
        c.font = F_HDR
        c.fill = FILL_NAVY
        c.number_format = FMT_PCT2
        c.alignment = Alignment(horizontal="right")

    for r_idx, ws_off in enumerate(w_steps, start=5):
        w_cell = ws_s.cell(r_idx, 1, f'=IFERROR(IF(ISNUMBER(Assumptions!$B$13),Assumptions!$B$13+({ws_off}),""),"")')
        w_cell.font = F_FORMULA_BOLD
        w_cell.fill = FILL_TOTAL
        w_cell.number_format = FMT_PCT2
        for c_idx in range(2, 7):
            g_col = get_column_letter(c_idx)
            formula = (
                f'=IFERROR(IF(OR(NOT({ready}),NOT(ISNUMBER($A{r_idx})),NOT(ISNUMBER({g_col}$4)),'
                f'$A{r_idx}<=0,$A{r_idx}<={g_col}$4),"",'
                f'NPV($A{r_idx},DCF!$C$12:$G$12)+(DCF!$G$12*(1+{g_col}$4)/($A{r_idx}-{g_col}$4))/((1+$A{r_idx})^5)),"")'
            )
            sc = ws_s.cell(r_idx, c_idx, formula)
            sc.font = F_FORMULA_BOLD if (r_idx == 7 and c_idx == 4) else F_FORMULA
            sc.number_format = FMT_CURR
            if r_idx == 7 and c_idx == 4:
                sc.fill = FILL_INPUT

    # ── 7. PeerComps ────────────────────────────────────────────────────────
    ws_p = wb.create_sheet("PeerComps")
    _setup_sheet(ws_p, f"{name} — Comparable Companies", "Non-positive EBITDA and Net Income multiples are automatically blanked by formula")
    p_headers = [
        "Company", "Market", "Standard", "Currency", "Period End",
        "Revenue", "EBITDA", "Net Income", "Market Cap", "Net Debt",
        "Enterprise Value", "EV/EBITDA", "P/E", "Exclusion Notes",
    ]
    for i, h in enumerate(p_headers, 1):
        c = ws_p.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY

    for idx, pr in enumerate(peers, start=5):
        cur = str(pr.get("currency") or currency)
        p_div = 1e9 if cur == "JPY" else 1e6
        ws_p.cell(idx, 1, pr.get("name") or pr.get("canonical_id") or "—").font = F_FORMULA
        ws_p.cell(idx, 2, pr.get("market") or "—").font = F_FORMULA
        ws_p.cell(idx, 3, pr.get("accounting_standard") or "—").font = F_FORMULA
        ws_p.cell(idx, 4, cur).font = F_FORMULA
        ws_p.cell(idx, 5, pr.get("period_end") or "—").font = F_FORMULA
        for col_i, key in ((6, "net_sales"), (7, "ebitda"), (8, "net_income")):
            c = ws_p.cell(idx, col_i, _safe_scaled(pr.get(key), p_div))
            c.font = F_INPUT
            c.number_format = FMT_CURR
        mc = ws_p.cell(idx, 9, None)
        mc.font = F_INPUT
        mc.fill = FILL_INPUT
        mc.border = BORDER_BOX
        mc.number_format = FMT_CURR
        debt_p = _safe_number(pr.get("total_debt"))
        cash_p = _safe_number(pr.get("cash_and_equivalents"))
        nd_val = _safe_scaled(debt_p - cash_p, p_div) if (debt_p is not None and cash_p is not None) else None
        nd = ws_p.cell(idx, 10, nd_val)
        nd.font = F_INPUT
        nd.number_format = FMT_CURR
        ev_c = ws_p.cell(idx, 11, f'=IFERROR(IF(ISNUMBER(I{idx}),I{idx}+N(J{idx}),""),"")')
        ev_c.font = F_FORMULA
        ev_c.number_format = FMT_CURR
        mult_ebitda = ws_p.cell(idx, 12, f'=IFERROR(IF(OR(NOT(ISNUMBER(K{idx})),NOT(ISNUMBER(G{idx})),G{idx}<=0),"",K{idx}/G{idx}),"")')
        mult_ebitda.font = F_FORMULA
        mult_ebitda.number_format = FMT_MULT
        mult_pe = ws_p.cell(idx, 13, f'=IFERROR(IF(OR(NOT(ISNUMBER(I{idx})),NOT(ISNUMBER(H{idx})),H{idx}<=0),"",I{idx}/H{idx}),"")')
        mult_pe.font = F_FORMULA
        mult_pe.number_format = FMT_MULT
        ebitda_num = _safe_number(pr.get("ebitda"))
        excl_note = pr.get("exclusion_reason") or (
            "non_positive_ebitda" if (ebitda_num is not None and ebitda_num <= 0) or pr.get("ebitda_positive") is False else ""
        )
        ws_p.cell(idx, 14, str(excl_note)).font = F_MUTED

    if peers:
        last_p = 4 + len(peers)
        ws_p.cell(last_p + 1, 1, "Median").font = F_FORMULA_BOLD
        ws_p.cell(last_p + 2, 1, "Average").font = F_FORMULA_BOLD
        for col_i, col_l in ((12, "L"), (13, "M")):
            c_med = ws_p.cell(last_p + 1, col_i, f'=IFERROR(MEDIAN({col_l}5:{col_l}{last_p}),"")')
            c_med.font = F_FORMULA_BOLD
            c_med.number_format = FMT_MULT
            c_avg = ws_p.cell(last_p + 2, col_i, f'=IFERROR(AVERAGE({col_l}5:{col_l}{last_p}),"")')
            c_avg.font = F_FORMULA
            c_avg.number_format = FMT_MULT
    else:
        ws_p.cell(5, 1, "No peer companies supplied.").font = F_MUTED

    # ── 8. Checks ───────────────────────────────────────────────────────────
    ws_c = wb.create_sheet("Checks")
    _setup_sheet(ws_c, f"{name} — Model Integrity & Readiness Checks", "Blank required inputs stay unlocked and counted here (never read as 0)")
    for i, h in enumerate(["Check", "Result", "Status"], 1):
        c = ws_c.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY

    neg_ebitda_formula = f'=IFERROR(COUNTIF(PeerComps!G5:G{4 + len(peers)},"<=0"),0)' if peers else 0
    checks = [
        (5, "Blank required DCF assumptions", "=COUNTBLANK(Assumptions!B5:B12)", '=IF(B5=0,"OK","ACTION REQUIRED")'),
        (6, "Blank WACC target debt weight", "=COUNTBLANK(WACC!B11)", '=IF(B6=0,"OK","ACTION REQUIRED")'),
        (7, "WACC > Terminal Growth check", '=IFERROR(IF(AND(ISNUMBER(Assumptions!B13),ISNUMBER(Assumptions!B12)),Assumptions!B13>Assumptions!B12,"PENDING"),"ERROR")', '=IF(B7=TRUE,"OK",IF(B7="PENDING","PENDING","ERROR: WACC <= g"))'),
        (8, "Bridge period alignment", "MISMATCH" if mismatch else "ALIGNED", '=IF(B8="ALIGNED","OK","REVIEW BS vs FY DATE")'),
        (9, "Non-positive EBITDA peers excluded", neg_ebitda_formula, '=IF(B9=0,"OK",B9&" EXCLUDED (BLANKED)")'),
        (10, "Formula error check (WACC/DCF/Bridge)", '=IF(OR(ISERROR(WACC!B13),ISERROR(DCF!B20),ISERROR(Bridge!B11),ISERROR(Bridge!B13),ISERROR(Bridge!B15)),"ERROR","OK")', '=IF(B10="OK","OK","CHECK FORMULAS")'),
        (11, "Overall DCF Readiness", "=Assumptions!B16", '=IF(B11=TRUE,"READY","FILL BLANK INPUTS")'),
    ]
    for r, lbl, f1, f2 in checks:
        ws_c.cell(r, 1, lbl).font = F_FORMULA
        ws_c.cell(r, 2, f1).font = F_FORMULA_BOLD
        ws_c.cell(r, 3, f2).font = F_WARN if (r == 8 and mismatch) else F_FORMULA_BOLD

    # ── 9. Sources ──────────────────────────────────────────────────────────
    ws_src = wb.create_sheet("Sources")
    _setup_sheet(ws_src, f"{name} — Statutory Filing Sources & Disclosures", "Value basis: latest_corrected")
    for i, h in enumerate(["Filing Type", "Period / Filed Date", "Stable Evidence URL"], 1):
        c = ws_src.cell(4, i, h)
        c.font = F_HDR
        c.fill = FILL_NAVY
    valid_sources = [s for s in sources if isinstance(s, dict)]
    for idx, s in enumerate(valid_sources, start=5):
        ws_src.cell(idx, 1, s.get("document_type_name") or s.get("form_type") or "Filing").font = F_FORMULA
        ws_src.cell(idx, 2, s.get("filed_at") or s.get("period_end") or s.get("submit_date") or "—").font = F_FORMULA
        ws_src.cell(idx, 3, s.get("url") or s.get("stable_url") or "—").font = F_LINK

    row_cursor = 5 + len(valid_sources) + 2
    ws_src.cell(row_cursor, 1, "Quality Flags & Omissions").font = F_SEC
    for qf in quality_flags:
        if not isinstance(qf, dict):
            continue
        row_cursor += 1
        ws_src.cell(row_cursor, 1, f"quality_flag:{qf.get('code')}").font = F_WARN
        ws_src.cell(row_cursor, 2, str(qf.get("message") or "")).font = F_MUTED
    for om in omissions:
        row_cursor += 1
        ws_src.cell(row_cursor, 1, f"omission:{om.get('section')}").font = F_MUTED
        ws_src.cell(row_cursor, 2, str(om.get("reason") or "")).font = F_MUTED

    for ws in wb.worksheets:
        _autofit(ws)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render live-formula .xlsx from get_valuation_model_pack JSON.")
    parser.add_argument("input_json", type=pathlib.Path, help="Path to MCP JSON output")
    parser.add_argument("output_xlsx", type=pathlib.Path, help="Destination .xlsx path")
    args = parser.parse_args(argv)
    payload = json.loads(args.input_json.read_text(encoding="utf-8"))
    render_valuation_workbook(payload, args.output_xlsx)
    print(f"OK: generated {args.output_xlsx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
