#!/usr/bin/env python3
"""Smoke tests for bundled PPTX and Excel deliverable renderers."""

from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DECK_SCRIPT = ROOT / "skills" / "company-deck-builder" / "scripts" / "render_deck.py"
EXCEL_SCRIPT = ROOT / "skills" / "financial-model-excel-builder" / "scripts" / "render_valuation_xlsx.py"

DECK_SAMPLE = {
    "data": {
        "company": {
            "name": "Example Corp",
            "edinet_code": "E00001",
            "ticker": "1234.T",
            "market": "JP EDINET",
            "accounting_standard": "IFRS",
            "currency": "JPY",
            "latest_fy_end": "2026-03-31",
        },
        "headline_kpis": [
            {"label": "Revenue", "value": 100000000000, "unit": "JPY", "yoy_change": 0.085, "period_end": "2026-03-31"},
            {"label": "Operating Income", "value": 12000000000, "unit": "JPY", "yoy_change": 0.12, "period_end": "2026-03-31"},
        ],
        "financial_trends": [
            {"period_end": "2024-03-31", "revenue": 85e9, "operating_income": 9e9, "operating_margin": 0.106, "roe": 0.09, "operating_cf": 11e9, "fcf": 7e9},
            {"period_end": "2025-03-31", "revenue": 92e9, "operating_income": 10.7e9, "operating_margin": 0.116, "roe": 0.10, "operating_cf": 12.5e9, "fcf": 8.2e9},
            {"period_end": "2026-03-31", "revenue": 100e9, "operating_income": 12e9, "operating_margin": 0.12, "roe": 0.11, "operating_cf": 14e9, "fcf": 9.5e9},
        ],
        "suggested_slide_plan": [
            {"kind": "cover", "title": "Example Corp"},
            {"kind": "executive_summary", "title": "Executive Summary"},
            {"kind": "financial_trends", "title": "Financial Trends"},
            {"kind": "sources", "title": "Sources & Omissions"},
        ],
        "omissions": [{"section": "peers", "reason": "No peer_codes supplied"}],
    },
    "quality_flags": [],
    "sources": [
        {
            "document_type_name": "Annual Securities Report",
            "period_end": "2026-03-31",
            "stable_url": "https://time2analyze.com/documents/example",
        }
    ],
}

VALUATION_SAMPLE = {
    "data": {
        "company": {
            "name": "Example Corp",
            "edinet_code": "E00001",
            "currency": "JPY",
            "accounting_standard": "IFRS",
        },
        "dcf_seeds": {
            "revenue_cagr_3y": 0.08,
            "avg_ebit_margin": 0.12,
            "avg_da_pct_revenue": 0.04,
            "avg_capex_pct_revenue": 0.05,
            "avg_nwc_pct_revenue": 0.06,
            "effective_tax_rate": 0.30,
            "terminal_growth": None,
        },
        "wacc_market_inputs": {
            "risk_free_10y": 0.012,
            "equity_risk_premium": 0.055,
            "unlevered_beta": 0.95,
            "observed_pre_tax_cost_of_debt": 0.018,
            "target_debt_weight": None,
        },
        "ev_to_equity_bridge": {
            "balance_sheet_date": "2026-03-31",
            "flow_period_end": "2026-03-31",
            "period_mismatch_warning": False,
            "cash_and_equivalents": 25e9,
            "total_debt": 15e9,
            "non_controlling_interest": 1e9,
            "preferred_stock": 0,
            "non_operating_investments": 2e9,
            "diluted_shares": 100000000,
        },
        "historical_drivers": [
            {"period_end": "2025-03-31", "revenue": 92e9, "ebit": 10.7e9, "da": 3.6e9, "ebitda": 14.3e9, "ocf": 12.5e9, "fcf": 8.2e9, "capex": 4.3e9, "nwc": 5.5e9, "interest_expense": 0.3e9, "cash": 22e9, "total_debt": 16e9, "equity": 70e9, "eps": 75.0},
            {"period_end": "2026-03-31", "revenue": 100e9, "ebit": 12.0e9, "da": 4.0e9, "ebitda": 16.0e9, "ocf": 14.0e9, "fcf": 9.5e9, "capex": 4.5e9, "nwc": 6.0e9, "interest_expense": 0.27e9, "cash": 25e9, "total_debt": 15e9, "equity": 78e9, "eps": 84.0},
        ],
        "peer_comps": {
            "peers": [
                {"name": "Peer A", "accounting_standard": "IFRS", "currency": "JPY", "period_end": "2026-03-31", "revenue": 120e9, "ebitda": 18e9, "net_income": 9e9, "market_cap": None, "net_debt": 5e9},
                {"name": "Peer B", "accounting_standard": "J-GAAP", "currency": "JPY", "period_end": "2026-03-31", "revenue": 50e9, "ebitda": -2e9, "net_income": -3e9, "market_cap": None, "net_debt": 4e9, "exclusion_reason": "Negative EBITDA"},
            ]
        },
        "analyst_inputs_required": ["terminal_growth", "target_debt_weight"],
    },
    "quality_flags": [],
    "sources": [
        {
            "document_type_name": "Annual Securities Report",
            "period_end": "2026-03-31",
            "stable_url": "https://time2analyze.com/documents/example",
        }
    ],
}


def main() -> int:
    import json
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
            assert len(prs.slides) >= 3, f"Expected >= 3 slides for {lang}, got {len(prs.slides)}"

        val_json = td / "val.json"
        val_json.write_text(json.dumps(VALUATION_SAMPLE), encoding="utf-8")
        out_xlsx = td / "model.xlsx"
        subprocess.run([sys.executable, str(EXCEL_SCRIPT), str(val_json), str(out_xlsx)], check=True)
        wb = load_workbook(str(out_xlsx), data_only=False)
        expected_sheets = ["Assumptions", "Historical", "WACC", "DCF", "Bridge", "Sensitivity", "PeerComps", "Checks", "Sources"]
        assert wb.sheetnames == expected_sheets, f"Unexpected sheets: {wb.sheetnames}"
        formula_count = sum(
            1
            for ws in wb.worksheets
            for row in ws.iter_rows(values_only=True)
            for v in row
            if isinstance(v, str) and v.startswith("=")
        )
        assert formula_count >= 50, f"Expected >= 50 live formulas, got {formula_count}"

    print(f"OK: render_deck.py (en/ja/zh) and render_valuation_xlsx.py ({len(expected_sheets)} sheets, {formula_count} formulas) passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
