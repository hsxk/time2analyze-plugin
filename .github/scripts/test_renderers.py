#!/usr/bin/env python3
"""Smoke tests for bundled PPTX and Excel deliverable renderers."""

from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DECK_SCRIPT = ROOT / "skills" / "company-deck-builder" / "scripts" / "render_deck.py"
EXCEL_SCRIPT = ROOT / "skills" / "financial-model-excel-builder" / "scripts" / "render_valuation_xlsx.py"

DECK_SAMPLE = {
    "data": {
        "market": "JP",
        "company": {
            "name": "Example Corp",
            "canonical_id": "E00001",
            "ticker": "1234.T",
            "market": "JP",
            "accounting_standard": "IFRS",
            "currency": "JPY",
            "fiscal_year_end": "2026-03-31",
        },
        "headline_kpis": [
            {"metric_key": "net_sales", "label": "Revenue", "value": 100e9, "unit": "JPY", "unit_kind": "currency", "yoy_change": 0.085, "period_end": "2026-03-31"},
            {"metric_key": "operating_income", "label": "Operating Income", "value": 12e9, "unit": "JPY", "unit_kind": "currency", "yoy_change": 0.12, "period_end": "2026-03-31"},
            {"metric_key": "operating_margin", "label": "Operating Margin", "value": 0.12, "unit": "fraction", "unit_kind": "pure_ratio", "period_end": "2026-03-31"},
            {"metric_key": "roe", "label": "ROE", "value": 0.11, "unit": "fraction", "unit_kind": "pure_ratio", "period_end": "2026-03-31"},
        ],
        "financial_trends": {
            "periods": ["2024-03-31", "2025-03-31", "2026-03-31"],
            "series": {
                "net_sales": [85e9, None, 100e9],
                "operating_income": [9e9, 10.7e9, 12e9],
                "operating_margin": [0.106, 0.116, 0.12],
                "roe": [0.09, 0.10, 0.11],
                "operating_cf": [11e9, 12.5e9, 14e9],
                "fcf": [7e9, 8.2e9, 9.5e9],
            },
        },
        "segments": {
            "market": "JP",
            "items": [
                {"segment_name": "Mobility", "fiscal_year": "2026", "revenue": 70e9, "segment_profit": 9e9},
                {"segment_name": "Zero Rev Unit", "fiscal_year": "2026", "revenue": 0.0, "segment_profit": -1e9},
            ],
        },
        "ownership_and_customers": {
            "top_holders": [
                {"shareholder_name": "Example Trust Bank", "shareholding_ratio": 0.30},
            ],
            "major_customers": [
                {"customer_name_raw": "Example Motors", "sales_ratio": 14.2},
            ],
        },
        "omissions": [{"section": "peers", "reason": "No peer_codes supplied"}],
    },
    "quality_flags": [],
    "sources": [
        {
            "document_id": "S100XXXX",
            "document_type": "120",
            "document_type_name": "Annual Securities Report",
            "filed_at": "2026-06-25T15:00:00+09:00",
            "is_correction": False,
            "url": "https://time2analyze.com/documents/S100XXXX",
        }
    ],
}

VALUATION_SAMPLE = {
    "data": {
        "target": {
            "name": "Example Corp",
            "canonical_id": "E00001",
            "market": "JP",
            "currency": "JPY",
            "accounting_standard": "IFRS",
            "latest_fy_end": "2026-03-31",
            "latest_bs_date": "2026-03-31",
        },
        "historical_drivers": {
            "periods": ["2024-03-31", "2025-03-31", "2026-03-31"],
            "series": {
                "net_sales": [85e9, 92e9, 100e9],
                "operating_income": [9e9, 10.7e9, 12e9],
                "depreciation_and_amortization": [3.2e9, 3.6e9, 4.0e9],
                "operating_cf": [11e9, 12.5e9, 14e9],
                "fcf": [7e9, 8.2e9, 9.5e9],
                "capex": [4.0e9, 4.3e9, 4.5e9],
                "interest_expense": [0.32e9, 0.30e9, 0.27e9],
                "cash_and_equivalents": [20e9, 22e9, 25e9],
                "total_debt": [17e9, 16e9, 15e9],
                "equity": [65e9, 70e9, 78e9],
            },
        },
        "dcf_seeds": {
            "revenue_growth_cagr": 0.084,
            "ebit_margin_median": 0.116,
            "da_margin_median": 0.039,
            "capex_margin_median": 0.046,
            "nwc_margin_median": None,
            "history_basis": "3-year historical median",
        },
        "wacc_market_inputs": {
            "risk_free_10y": 0.012,
            "equity_risk_premium": 0.055,
            "bottom_up_levered_beta": 0.95,
            "observed_pre_tax_cost_of_debt": 0.018,
            "latest_equity_price": None,
        },
        "ev_to_equity_bridge": {
            "balance_sheet_date": "2026-03-31",
            "flow_period_end": "2026-03-31",
            "period_mismatch_warning": False,
            "cash_and_equivalents": {"value": 25e9, "period_end": "2026-03-31"},
            "total_debt": {"value": 15e9, "period_end": "2026-03-31"},
        },
        "peer_comps": {
            "peers": [
                {"name": "Peer A", "accounting_standard": "IFRS", "currency": "JPY", "period_end": "2026-03-31", "net_sales": 120e9, "ebitda": 18e9, "net_income": 9e9, "ebitda_positive": True, "total_debt": 15e9, "cash_and_equivalents": 10e9},
                {"name": "Peer B", "accounting_standard": "J-GAAP", "currency": "JPY", "period_end": "2026-03-31", "net_sales": 50e9, "ebitda": -2e9, "net_income": -3e9, "ebitda_positive": False, "total_debt": 9e9, "cash_and_equivalents": 5e9, "exclusion_reason": "non_positive_ebitda"},
            ]
        },
        "analyst_inputs_required": [
            {"field": "terminal_growth", "value": None, "reason": "not_in_filings_analyst_judgment_required"},
            {"field": "normalized_cash_tax_rate", "value": None, "reason": "verify_statutory_or_normalized_effective_tax_rate"},
        ],
    },
    "quality_flags": [],
    "sources": [
        {
            "document_id": "S100XXXX",
            "document_type": "120",
            "document_type_name": "Annual Securities Report",
            "filed_at": "2026-06-25T15:00:00+09:00",
            "is_correction": False,
            "url": "https://time2analyze.com/documents/S100XXXX",
        }
    ],
}


DECK_EDGE_CASE_SAMPLE = {
    "data": {
        "market": "JP",
        "company": {
            "name": "Very Long Global Industrial Holdings & Consolidated Technologies International Corporation KK (Extraordinary Restructuring Group)",
            "canonical_id": "E99999",
            "ticker": "9999.T",
            "market": "JP",
            "accounting_standard": "J-GAAP",
            "currency": "JPY",
            "fiscal_year_end": "2026-03-31",
        },
        "headline_kpis": [
            {"metric_key": "net_sales", "label": "Consolidated Net Sales & Operating Revenue (Extremely Long Label)", "value": None, "unit": "JPY", "unit_kind": "currency", "yoy_change": None, "period_end": "2026-03-31"},
            {"metric_key": "ebitda", "label": "EBITDA", "value": -4.5e9, "unit": "JPY", "unit_kind": "currency", "yoy_change": -0.45, "period_end": "2026-03-31"},
            {"metric_key": "operating_margin", "label": "Operating Margin", "value": -0.185, "unit": "fraction", "unit_kind": "pure_ratio", "period_end": "2026-03-31"},
        ],
        "financial_trends": {
            "periods": ["2024-03-31", "2025-03-31", "2026-03-31"],
            "series": {
                "net_sales": [None, 30e9, 25e9],
                "operating_income": [-2e9, -3.5e9, -4.6e9],
                "net_income": [-3e9, -4.1e9, -5.2e9],
                "operating_margin": [None, -0.117, -0.184],
                "roe": [-0.08, -0.12, None],
                "operating_cf": [-1e9, None, -2.5e9],
                "fcf": [-2e9, -3e9, -4e9],
            },
        },
        # Empty segments dict should NOT emit a blank slide
        "segments": {"market": "JP", "items": []},
        "ownership_and_customers": {"top_holders": [], "major_customers": []},
        "peers_and_industry": {
            "peer_rows": [
                {"name": "Very Long Peer Company Name Exceeding Typical Table Column Width Corp", "accounting_standard": "IFRS", "currency": None, "net_sales": None, "ebitda": -3.2e9, "ebitda_positive": False},
            ]
        },
        "risk_and_disclosures": {"risk": {"observed_flags": ["going_concern_note", "material_weakness_icfr"]}},
        "fx": None,
        "omissions": [{"section": "segments", "reason": "No segment table disclosed"}],
    },
    "quality_flags": [{"code": "partial_result", "message": "Some historical series values are null."}],
    "sources": [],
}

VALUATION_EDGE_CASE_SAMPLE = {
    "data": {
        "target": {
            "name": "Distressed Zero-Debt Corp",
            "canonical_id": "E99999",
            "market": "JP",
            "currency": "JPY",
            "accounting_standard": "J-GAAP",
            "latest_fy_end": "2026-03-31",
            "latest_bs_date": "2025-12-31",
        },
        "historical_drivers": {
            "periods": ["2024-03-31", "2025-03-31", "2026-03-31"],
            "series": {
                "net_sales": [28e9, 26e9, 24e9],
                "operating_income": [-1e9, -2.5e9, -3.2e9],
                "depreciation_and_amortization": [1.0e9, 1.0e9, 0.9e9],
                "operating_cf": [-0.5e9, None, -1.8e9],
                "fcf": [-1.2e9, -2.0e9, -2.5e9],
                "interest_expense": [None, None, None],
                "cash_and_equivalents": [None, 5e9, None],
                "total_debt": [None, None, None],
                "equity": [15e9, 12e9, 9e9],
            },
        },
        "dcf_seeds": {
            "revenue_growth_cagr": -0.05,
            "ebit_margin_median": -0.10,
            "da_margin_median": 0.04,
            "capex_margin_median": None,
            "nwc_margin_median": None,
        },
        "wacc_market_inputs": {
            "risk_free_10y": 0.012,
            "equity_risk_premium": 0.055,
            "bottom_up_levered_beta": None,
            "observed_pre_tax_cost_of_debt": None,
            "latest_equity_price": {"close": 0},
        },
        "ev_to_equity_bridge": {
            "balance_sheet_date": "2025-12-31",
            "flow_period_end": "2026-03-31",
            "period_mismatch_warning": True,
            "cash_and_equivalents": {"value": None, "period_end": "2025-12-31"},
            "total_debt": {"value": None, "period_end": "2025-12-31"},
            "diluted_shares": {"value": 0, "period_end": "2025-12-31"},
        },
        "peer_comps": {
            "peers": [
                {"name": "Loss Peer", "accounting_standard": "J-GAAP", "currency": "JPY", "period_end": "2026-03-31", "net_sales": 20e9, "ebitda": -5e9, "net_income": -6e9, "ebitda_positive": False, "total_debt": None, "cash_and_equivalents": None},
                {"name": "Zero EBITDA Peer", "accounting_standard": "IFRS", "currency": "JPY", "period_end": "2026-03-31", "net_sales": 10e9, "ebitda": 0.0, "net_income": 0.0, "ebitda_positive": False, "total_debt": 2e9, "cash_and_equivalents": 1e9},
            ]
        },
    },
    "quality_flags": [{"code": "comparability_limitation", "message": "Negative EBITDA peers excluded."}],
    "sources": [
        {
            "document_id": "S100YYYY",
            "document_type_name": "Annual Securities Report",
            "filed_at": "2026-06-25T15:00:00+09:00",
            "url": "https://time2analyze.com/documents/S100YYYY",
        }
    ],
}


def _load_deck_module():
    spec = importlib.util.spec_from_file_location("render_deck", DECK_SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify_deck_contracts() -> None:
    """Stdlib-only checks verifying render_deck.py against live edinet-mcp/edinet-api shapes."""
    rd = _load_deck_module()

    # Ratio KPI detection (live pure_ratio/fraction plus legacy pure/ratio)
    assert rd._is_ratio_kpi({"unit_kind": "pure_ratio", "unit": "fraction"})
    assert rd._is_ratio_kpi({"unit": "pure"})
    assert rd._is_ratio_kpi({"unit": "ratio"})
    assert not rd._is_ratio_kpi({"unit_kind": "currency", "unit": "JPY"})

    # Chart series preserve missing points as None and reject NaN/Inf/bool (never fabricating 0)
    assert rd._chart_series_values([85e9, None, 100e9], 3, divisor=1e9) == [85.0, None, 100.0]
    assert rd._chart_series_values([0.1, float("nan"), float("inf"), True], 5, scale=100.0) == [10.0, None, None, None, None]
    assert rd._fmt_num(True, 1.0) == "—"
    assert rd._fmt_num(float("nan"), 1.0) == "—"

    # JP segments read live revenue / segment_profit / fiscal_year and keep 0.0
    jp_headers, jp_rows = rd._build_segment_table(
        DECK_SAMPLE["data"]["segments"], fy_end="2026-03-31", divisor=1e9, unit_lbl="JPY bn"
    )
    assert jp_headers == ["Segment", "Period", "Revenue (JPY bn)", "Segment Profit (JPY bn)"]
    assert jp_rows == [
        ["Mobility", "2026", "70.0", "9.0"],
        ["Zero Rev Unit", "2026", "0.0", "-1.0"],
    ]

    # US segments read live us_segment_tools.py axes / metric_key / periods[].rows[]
    us_headers, us_rows = rd._build_segment_table(
        {
            "market": "US",
            "breakdowns": [
                {
                    "axes": ["Business Segments"],
                    "metric_key": "net_sales",
                    "periods": [
                        {
                            "period_end": "2025-09-27",
                            "rows": [
                                {"name": "iPhone", "value": 200e9},
                                {"name": "Services", "value": 96e9},
                            ],
                        }
                    ],
                }
            ],
        },
        fy_end="2025-09-27",
        divisor=1e9,
        unit_lbl="USD bn",
    )
    assert us_headers[0] == "Breakdown / Member"
    assert us_rows == [
        ["Business Segments: iPhone", "2025-09-27", "200", "net_sales"],
        ["Business Segments: Services", "2025-09-27", "96.0", "net_sales"],
    ]

    # Shareholders: JP shareholding_ratio is a 0-1 fraction; US percent_of_class is already 0-100 pct
    assert rd._build_holder_rows([
        {"shareholder_name": "JP Holder", "shareholding_ratio": 0.30},
        {"shareholder_name": "Zero Fraction", "shareholding_ratio": 0.0},
        {"shareholder_name": "Bad Fraction", "shareholding_ratio": float("nan")},
        {"reporting_person_name": "US Holder", "percent_of_class": 8.5},
        {"reporting_person_name": "US Zero", "percent_of_class": 0.0},
    ]) == [
        ["JP Holder", "30.00%"],
        ["Zero Fraction", "0.00%"],
        ["Bad Fraction", "—"],
        ["US Holder", "8.50%"],
        ["US Zero", "0.00%"],
    ]

    # Customers: JP customer_name_raw/sales_ratio and US customer_name/revenue_share_pct (0.0 kept)
    assert rd._build_customer_rows([
        {"customer_name_raw": "Example Motors", "sales_ratio": 14.2},
        {"customer_name": "Combined", "is_group": True, "revenue_share_pct": 0.0},
        {"customer_name_normalized": "Normalized Co", "sales_ratio": None},
    ]) == [
        ["Example Motors", "14.2%"],
        ["Combined [Combined Group]", "0.0%"],
        ["Normalized Co", "—"],
    ]

    # Sources read envelope.py filed_at and url first
    assert rd._build_source_rows(DECK_SAMPLE["sources"]) == [
        ["Annual Securities Report", "2026-06-25T15:00:00+09:00", "https://time2analyze.com/documents/S100XXXX"]
    ]
    assert rd._build_source_rows([{"form_type": "10-K", "period_end": "2025-09-27", "stable_url": "https://example.com"}]) == [
        ["10-K", "2025-09-27", "https://example.com"]
    ]

    # Truncation and localization contracts
    assert rd._truncate("A" * 100, 20).endswith("…") and len(rd._truncate("A" * 100, 20)) == 20
    ja_headers, _ = rd._build_segment_table(
        DECK_SAMPLE["data"]["segments"], fy_end="2026-03-31", divisor=1e9, unit_lbl="JPY bn", lang="ja"
    )
    assert ja_headers[0] == "セグメント"
    zh_headers, _ = rd._build_segment_table(
        DECK_SAMPLE["data"]["segments"], fy_end="2026-03-31", divisor=1e9, unit_lbl="JPY bn", lang="zh"
    )
    assert zh_headers[0] == "业务分部"
    # Empty segments dict returns zero rows
    _, empty_seg_rows = rd._build_segment_table(
        {"market": "JP", "items": []}, fy_end="2026-03-31", divisor=1e9, unit_lbl="JPY bn"
    )
    assert empty_seg_rows == []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify deliverable renderer contracts and smoke-test outputs.")
    parser.add_argument("--contracts-only", action="store_true", help="Run stdlib-only contract checks without python-pptx/openpyxl")
    args = parser.parse_args(argv)

    verify_deck_contracts()
    if args.contracts_only:
        print("OK: render_deck.py live MCP contract assertions passed (stdlib-only)")
        return 0

    from openpyxl import load_workbook
    from pptx import Presentation

    with tempfile.TemporaryDirectory() as tmp:
        td = pathlib.Path(tmp)

        deck_json = td / "deck.json"
        deck_json.write_text(json.dumps(DECK_SAMPLE), encoding="utf-8")
        for lang in ("en", "ja", "zh"):
            out_pptx = td / f"deck_{lang}.pptx"
            subprocess.run([sys.executable, str(DECK_SCRIPT), str(deck_json), str(out_pptx), "--lang", lang], check=True)
            prs = Presentation(str(out_pptx))
            assert len(prs.slides) >= 6, f"Expected >= 6 slides for {lang}, got {len(prs.slides)}"

        # Edge-case deck: missing/empty segments, negative EBITDA/margins, null FX/metrics, long names
        edge_deck_json = td / "deck_edge.json"
        edge_deck_json.write_text(json.dumps(DECK_EDGE_CASE_SAMPLE), encoding="utf-8")
        for lang in ("en", "ja", "zh"):
            out_edge_pptx = td / f"deck_edge_{lang}.pptx"
            subprocess.run([sys.executable, str(DECK_SCRIPT), str(edge_deck_json), str(out_edge_pptx), "--lang", lang], check=True)
            prs_edge = Presentation(str(out_edge_pptx))
            # cover + exec + trends + peers_risk + sources = 5 (empty segments & empty own_cust skipped)
            assert len(prs_edge.slides) == 5, f"Expected 5 slides for edge {lang}, got {len(prs_edge.slides)}"

        val_json = td / "val.json"
        val_json.write_text(json.dumps(VALUATION_SAMPLE), encoding="utf-8")
        out_xlsx = td / "model.xlsx"
        subprocess.run([sys.executable, str(EXCEL_SCRIPT), str(val_json), str(out_xlsx)], check=True)
        wb = load_workbook(str(out_xlsx), data_only=False)
        expected_sheets = ["Assumptions", "Historical", "WACC", "DCF", "Bridge", "Sensitivity", "PeerComps", "Checks", "Sources"]
        assert wb.sheetnames == expected_sheets, f"Unexpected sheets: {wb.sheetnames}"
        # Verify blank analyst inputs stay None (never defaulted to 0)
        ws_a = wb["Assumptions"]
        assert ws_a["B11"].value is None, "Normalized Cash Tax Rate must stay blank"
        assert ws_a["B12"].value is None, "Terminal Growth Rate must stay blank"
        assert ws_a["B14"].value is None, "Null share price must stay blank"
        # Verify D&A alias picked up in Historical and Sources reads filed_at
        assert wb["Historical"]["B7"].value is not None, "Historical D&A should read depreciation_and_amortization"
        assert "2026-06-25" in str(wb["Sources"]["B5"].value), "Sources should display filed_at"
        # Verify Sensitivity cells guard WACC <= g with IFERROR
        sens_formula = str(wb["Sensitivity"]["B5"].value)
        assert sens_formula.startswith("=IFERROR(") and "<=" in sens_formula, f"Expected IFERROR WACC<=g guard, got {sens_formula}"
        # Verify zero Excel error tokens in any cell
        excel_errors = ("#DIV/0!", "#VALUE!", "#REF!", "#NAME?", "#N/A", "#NUM!")
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str):
                        assert not any(err in v for err in excel_errors), f"Found Excel error token in {ws.title}: {v}"
        formula_count = sum(
            1
            for ws in wb.worksheets
            for row in ws.iter_rows(values_only=True)
            for v in row
            if isinstance(v, str) and v.startswith("=")
        )
        assert formula_count >= 50, f"Expected >= 50 live formulas, got {formula_count}"

        # Edge-case valuation: negative EBITDA, missing beta/debt/cash, zero share price & diluted shares, period mismatch
        edge_val_json = td / "val_edge.json"
        edge_val_json.write_text(json.dumps(VALUATION_EDGE_CASE_SAMPLE), encoding="utf-8")
        out_edge_xlsx = td / "model_edge.xlsx"
        subprocess.run([sys.executable, str(EXCEL_SCRIPT), str(edge_val_json), str(out_edge_xlsx)], check=True)
        wb_edge = load_workbook(str(out_edge_xlsx), data_only=False)
        assert wb_edge.sheetnames == expected_sheets
        assert wb_edge["Assumptions"]["B14"].value is None, "Zero share price must be treated as blank"
        assert wb_edge["Bridge"]["B12"].value is None, "Zero diluted shares must be treated as blank"
        assert wb_edge["WACC"]["B7"].value is None, "Missing beta must stay blank"
        assert wb_edge["WACC"]["B9"].value is None, "Missing Kd must stay blank"
        assert "B11=0" in str(wb_edge["WACC"]["B13"].value), "WACC must handle 0% debt weight when Kd is blank"
        assert wb_edge["PeerComps"]["N5"].value == "non_positive_ebitda", "Negative EBITDA peer must be flagged"
        assert wb_edge["PeerComps"]["N6"].value == "non_positive_ebitda", "Zero EBITDA peer must be flagged"
        assert wb_edge["Checks"]["B8"].value == "MISMATCH", "Period mismatch must be flagged on Checks"
        for ws in wb_edge.worksheets:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str):
                        assert not any(err in v for err in excel_errors), f"Found Excel error token in edge {ws.title}: {v}"

    print(f"OK: contracts, render_deck.py (en/ja/zh + edge cases), and render_valuation_xlsx.py ({len(expected_sheets)} sheets, {formula_count} formulas + edge cases) passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
