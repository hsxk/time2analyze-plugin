#!/usr/bin/env python3
"""Smoke tests for bundled PPTX and Excel deliverable renderers."""

from __future__ import annotations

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
            {"label": "Revenue", "value": 100e9, "unit": "JPY", "yoy_change": 0.085, "period_end": "2026-03-31"},
            {"label": "Operating Income", "value": 12e9, "unit": "JPY", "yoy_change": 0.12, "period_end": "2026-03-31"},
            {"label": "Operating Margin", "value": 0.12, "unit": "ratio", "period_end": "2026-03-31"},
            {"label": "ROE", "value": 0.11, "unit": "ratio", "period_end": "2026-03-31"},
        ],
        "financial_trends": {
            "periods": ["2024-03-31", "2025-03-31", "2026-03-31"],
            "series": {
                "net_sales": [85e9, 92e9, 100e9],
                "operating_income": [9e9, 10.7e9, 12e9],
                "operating_margin": [0.106, 0.116, 0.12],
                "roe": [0.09, 0.10, 0.11],
                "operating_cf": [11e9, 12.5e9, 14e9],
                "free_cash_flow": [7e9, 8.2e9, 9.5e9],
            },
        },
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
                "free_cash_flow": [7e9, 8.2e9, 9.5e9],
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
            "cash_and_equivalents": 25e9,
            "total_debt": 15e9,
            "non_controlling_interest": 1e9,
            "preferred_stock": 0,
            "non_operating_investments": 2e9,
            "diluted_shares": 100000000,
        },
        "peer_comps": {
            "peers": [
                {"name": "Peer A", "accounting_standard": "IFRS", "currency": "JPY", "period_end": "2026-03-31", "revenue": 120e9, "ebitda": 18e9, "net_income": 9e9, "market_cap": None, "net_debt": 5e9},
                {"name": "Peer B", "accounting_standard": "J-GAAP", "currency": "JPY", "period_end": "2026-03-31", "revenue": 50e9, "ebitda": -2e9, "net_income": -3e9, "market_cap": None, "net_debt": 4e9, "exclusion_reason": "Negative EBITDA"},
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
            "document_type_name": "Annual Securities Report",
            "period_end": "2026-03-31",
            "stable_url": "https://time2analyze.com/documents/example",
        }
    ],
}


def main() -> int:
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
            assert len(prs.slides) >= 4, f"Expected >= 4 slides for {lang}, got {len(prs.slides)}"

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
