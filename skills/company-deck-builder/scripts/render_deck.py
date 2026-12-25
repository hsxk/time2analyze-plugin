#!/usr/bin/env python3
"""Deterministic investment-banking PPTX renderer for `get_company_deck_data`.

Usage:
    python3 render_deck.py <deck_data.json> <output.pptx> [--lang ja|en|zh]

Requires:
    pip install python-pptx
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from typing import Any

# Institutional Navy & Slate palette (aligned with edinet-ui companyProfileDeck.ts)
C_NAVY_RGB = (0x10, 0x23, 0x42)
C_INK_RGB = (0x11, 0x1E, 0x34)
C_BLUE_RGB = (0x23, 0x4A, 0xAB)
C_TEAL_RGB = (0x00, 0x84, 0x7D)
C_AMBER_RGB = (0xB4, 0x7B, 0x2C)
C_MUTED_RGB = (0x53, 0x64, 0x7C)
C_PAPER_RGB = (0xF2, 0xF5, 0xFA)
C_LIGHT_BLUE_RGB = (0xE8, 0xEF, 0xFC)
C_LINE_RGB = (0xD9, 0xE2, 0xEE)
C_WHITE_RGB = (0xFF, 0xFF, 0xFF)

FONT_BY_LANG = {
    "en": "Arial",
    "ja": "Meiryo",
    "zh": "Microsoft YaHei",
}

COPY = {
    "en": {
        "kicker": "COMPANY OVERVIEW BRIEFING",
        "exec": "Executive Summary — Headline KPIs",
        "trends": "Financial Trends (Annual, Consolidated)",
        "segments": "Business Segments Breakdown",
        "own_cust": "Major Shareholders & Customer Concentration",
        "peers_risk": "Peer Comparison & Risk Signals",
        "sources": "Data Sources, Quality Flags & Omissions",
        "footer": "Source: Statutory EDINET / SEC filings via Time2Analyze (latest corrected basis)",
        "no_data": "—",
    },
    "ja": {
        "kicker": "企業概要ブリーフィング",
        "exec": "エグゼクティブサマリー（主要KPI）",
        "trends": "業績推移（通期・連結）",
        "segments": "セグメント別構成",
        "own_cust": "大株主・主要顧客（売上高10%以上）",
        "peers_risk": "同業比較・リスクシグナル",
        "sources": "出典・品質フラグ・未掲載項目",
        "footer": "出所：EDINET / SEC 法定開示データ（Time2Analyze 経由・最新訂正反映ベース）",
        "no_data": "—",
    },
    "zh": {
        "kicker": "公司概览简报",
        "exec": "核心财务亮点（Headline KPIs）",
        "trends": "年度财务趋势（合并口径）",
        "segments": "业务分部结构",
        "own_cust": "主要股东与大客户集中度（≥10%）",
        "peers_risk": "同业对比与风险信号",
        "sources": "数据来源、质量标记与缺失说明",
        "footer": "来源：EDINET / SEC 法定披露数据（经由 Time2Analyze · 最新更正口径）",
        "no_data": "—",
    },
}


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _scale_for_currency(currency: str, values: list[float | None]) -> tuple[float, str]:
    nums = [abs(v) for v in values if _is_finite_number(v)]
    peak = max(nums) if nums else 0.0
    if currency == "JPY":
        if peak >= 1e11:
            return 1e9, "JPY bn"
        return 1e6, "JPY mn"
    if peak >= 1e9:
        return 1e9, f"{currency} bn"
    return 1e6, f"{currency} mn"


def _fmt_num(val: float | None, divisor: float = 1.0, *, is_ratio: bool = False) -> str:
    if not _is_finite_number(val):
        return "—"
    if is_ratio:
        return f"{val * 100:.1f}%"
    scaled = val / divisor
    if not math.isfinite(scaled):
        return "—"
    if abs(scaled) >= 100:
        return f"{scaled:,.0f}"
    return f"{scaled:,.1f}"


def _is_ratio_kpi(item: dict[str, Any]) -> bool:
    return item.get("unit_kind") == "pure_ratio" or item.get("unit") in {"fraction", "pure", "ratio"}


def _chart_series_values(
    values: list[Any] | None,
    period_count: int,
    *,
    divisor: float = 1.0,
    scale: float = 1.0,
) -> list[float | None]:
    """Scale chart values while preserving missing points as None (never fabricating 0)."""
    src = list(values or [])
    out: list[float | None] = []
    for i in range(period_count):
        v = src[i] if i < len(src) else None
        if not _is_finite_number(v):
            out.append(None)
        else:
            scaled = (v / divisor) * scale
            out.append(round(scaled, 2) if math.isfinite(scaled) else None)
    return out


def _build_segment_table(
    segments: dict[str, Any],
    *,
    fy_end: str,
    divisor: float,
    unit_lbl: str,
) -> tuple[list[str], list[list[str]]]:
    seg_rows: list[list[str]] = []
    if segments.get("market") == "JP":
        for item in (segments.get("items") or [])[:10]:
            rev = item.get("revenue")
            if rev is None:
                rev = item.get("external_revenue")
            if rev is None:
                rev = item.get("sales")
            profit = item.get("segment_profit")
            if profit is None:
                profit = item.get("operating_income")
            period = item.get("fiscal_year") or item.get("fiscal_year_end") or item.get("period_end") or fy_end
            seg_rows.append(
                [
                    str(item.get("segment_name") or item.get("name") or "—"),
                    str(period),
                    _fmt_num(rev, divisor),
                    _fmt_num(profit, divisor),
                ]
            )
        headers = ["Segment", "Period", f"Revenue ({unit_lbl})", f"Segment Profit ({unit_lbl})"]
        return headers, seg_rows

    for bd in (segments.get("breakdowns") or [])[:4]:
        axes = bd.get("axes")
        bname = " / ".join(str(a) for a in axes) if isinstance(axes, list) and axes else str(
            bd.get("axis_name") or bd.get("breakdown") or "Segment"
        )
        metric = str(bd.get("metric_key") or bd.get("metric") or "—")
        periods = bd.get("periods")
        if isinstance(periods, list) and periods:
            latest_period = periods[0] if isinstance(periods[0], dict) else {}
            p_end = str(latest_period.get("period_end") or fy_end)
            for row in (latest_period.get("rows") or [])[:4]:
                seg_rows.append(
                    [
                        f"{bname}: {row.get('name') or row.get('member_name') or '—'}",
                        p_end,
                        _fmt_num(row.get("value"), divisor),
                        metric,
                    ]
                )
        else:
            for m in (bd.get("members") or [])[:4]:
                seg_rows.append(
                    [
                        f"{bname}: {m.get('member_name') or m.get('name') or '—'}",
                        str(m.get("period_end") or fy_end),
                        _fmt_num(m.get("value"), divisor),
                        metric,
                    ]
                )
    headers = ["Breakdown / Member", "Period End", f"Amount ({unit_lbl})", "Metric"]
    return headers, seg_rows


def _build_holder_rows(top_holders: list[dict[str, Any]]) -> list[list[str]]:
    """Format JP (shareholding_ratio: 0-1 fraction) and US (percent_of_class: 0-100 pct) holders."""
    rows: list[list[str]] = []
    for h in top_holders[:8]:
        name = (
            h.get("shareholder_name")
            or h.get("reporting_person_name")
            or h.get("owner_name")
            or "—"
        )
        jp_ratio = h.get("shareholding_ratio")
        pct_val: float | None = None
        if jp_ratio is not None:
            pct_val = jp_ratio * 100.0 if _is_finite_number(jp_ratio) else None
        else:
            raw_pct = h.get("percent_of_class")
            if raw_pct is None:
                raw_pct = h.get("ownership_pct")
            pct_val = float(raw_pct) if _is_finite_number(raw_pct) else None
        pct_s = f"{pct_val:.2f}%" if pct_val is not None and math.isfinite(pct_val) else "—"
        rows.append([str(name), pct_s])
    return rows


def _build_customer_rows(customers: list[dict[str, Any]]) -> list[list[str]]:
    """Format JP (customer_name_raw / sales_ratio pct) and US (customer_name / revenue_share_pct) rows."""
    rows: list[list[str]] = []
    for c in customers[:8]:
        cname = str(
            c.get("customer_name")
            or c.get("customer_name_raw")
            or c.get("customer_name_normalized")
            or c.get("name")
            or "—"
        )
        if c.get("is_group"):
            cname = f"{cname} [Combined Group]"
        pct = c.get("revenue_share_pct")
        if pct is None:
            pct = c.get("sales_ratio")
        pct_s = f"{pct:.1f}%" if _is_finite_number(pct) else "—"
        rows.append([cname, pct_s])
    return rows


def _build_source_rows(sources: list[dict[str, Any]]) -> list[list[str]]:
    rows: list[list[str]] = []
    for s in sources[:8]:
        rows.append(
            [
                str(s.get("document_type_name") or s.get("form_type") or "Filing"),
                str(s.get("filed_at") or s.get("period_end") or s.get("submit_date") or "—"),
                str(s.get("url") or s.get("stable_url") or "—"),
            ]
        )
    return rows


def _pptx_palette() -> dict[str, Any]:
    from pptx.dml.color import RGBColor

    return {
        "NAVY": RGBColor(*C_NAVY_RGB),
        "INK": RGBColor(*C_INK_RGB),
        "BLUE": RGBColor(*C_BLUE_RGB),
        "TEAL": RGBColor(*C_TEAL_RGB),
        "AMBER": RGBColor(*C_AMBER_RGB),
        "MUTED": RGBColor(*C_MUTED_RGB),
        "PAPER": RGBColor(*C_PAPER_RGB),
        "LIGHT_BLUE": RGBColor(*C_LIGHT_BLUE_RGB),
        "LINE": RGBColor(*C_LINE_RGB),
        "WHITE": RGBColor(*C_WHITE_RGB),
    }


def _add_header_footer(
    slide: Any,
    *,
    chapter: str,
    title: str,
    page_num: int,
    total_pages: int,
    font_name: str,
    footer_text: str,
) -> None:
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    pal = _pptx_palette()
    # Chapter kicker
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(10.0), Inches(0.26))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = chapter.upper()
    p.font.name = font_name
    p.font.size = Pt(8.5)
    p.font.bold = True
    p.font.color.rgb = pal["BLUE"]

    # Title
    tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.46), Inches(12.23), Inches(0.52))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = title
    p2.font.name = font_name
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = pal["NAVY"]

    # Thin divider rule
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.06), Inches(12.23), Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = pal["LINE"]
    line.line.fill.background()

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.06), Inches(10.5), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = footer_text
    fp.font.name = font_name
    fp.font.size = Pt(7.5)
    fp.font.color.rgb = pal["MUTED"]

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.06), Inches(1.18), Inches(0.3))
    pgp = pg.text_frame.paragraphs[0]
    pgp.text = f"{page_num} / {total_pages}"
    pgp.alignment = PP_ALIGN.RIGHT
    pgp.font.name = font_name
    pgp.font.size = Pt(8)
    pgp.font.color.rgb = pal["MUTED"]


def _style_table(
    table: Any,
    headers: list[str],
    rows: list[list[str]],
    *,
    font_name: str,
    right_cols: set[int] | None = None,
) -> None:
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Pt

    pal = _pptx_palette()
    right_cols = right_cols or set()
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = pal["NAVY"]
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = font_name
        p.font.size = Pt(8.5)
        p.font.bold = True
        p.font.color.rgb = pal["WHITE"]
        p.alignment = PP_ALIGN.RIGHT if c_idx in right_cols else PP_ALIGN.LEFT

    for r_idx, row in enumerate(rows, start=1):
        bg = pal["PAPER"] if r_idx % 2 == 0 else pal["WHITE"]
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = font_name
            p.font.size = Pt(8.5)
            p.font.color.rgb = pal["INK"]
            p.alignment = PP_ALIGN.RIGHT if c_idx in right_cols else PP_ALIGN.LEFT


def render_deck(payload: dict[str, Any], output_path: pathlib.Path, lang: str = "en") -> None:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt

    pal = _pptx_palette()
    C_NAVY = pal["NAVY"]
    C_BLUE = pal["BLUE"]
    C_TEAL = pal["TEAL"]
    C_AMBER = pal["AMBER"]
    C_MUTED = pal["MUTED"]
    C_PAPER = pal["PAPER"]
    C_LIGHT_BLUE = pal["LIGHT_BLUE"]
    C_LINE = pal["LINE"]
    C_WHITE = pal["WHITE"]
    data = payload.get("data") if isinstance(payload.get("data"), dict) else payload
    sources = payload.get("sources") or []
    quality_flags = payload.get("quality_flags") or []
    copy = COPY.get(lang, COPY["en"])
    font_name = FONT_BY_LANG.get(lang, "Arial")

    company = data.get("company") or {}
    company_name = str(company.get("name") or company.get("canonical_id") or "Company")
    ticker = str(company.get("ticker") or "")
    market = str(company.get("market") or data.get("market") or "")
    currency = str(company.get("currency") or ("USD" if market == "US" else "JPY"))
    acct_std = str(company.get("accounting_standard") or "—")
    fy_end = str(company.get("fiscal_year_end") or "—")

    trends = data.get("financial_trends") or {}
    periods = trends.get("periods") or []
    series = trends.get("series") or {}
    kpis = data.get("headline_kpis") or []
    segments = data.get("segments")
    own_cust = data.get("ownership_and_customers") or {}
    top_holders = own_cust.get("top_holders") or []
    customers = own_cust.get("major_customers") or []
    peers_block = data.get("peers_and_industry") or {}
    peer_rows = peers_block.get("peer_rows") or []
    risk_block = (data.get("risk_and_disclosures") or {}).get("risk") or {}
    omissions = data.get("omissions") or []

    # Determine which slides will be emitted
    slides_to_build = ["cover", "exec"]
    if periods:
        slides_to_build.append("trends")
    if segments:
        slides_to_build.append("segments")
    if top_holders or customers:
        slides_to_build.append("own_cust")
    if peer_rows or risk_block.get("observed_flags"):
        slides_to_build.append("peers_risk")
    slides_to_build.append("sources")
    total_pages = len(slides_to_build)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    page_num = 0
    for kind in slides_to_build:
        page_num += 1
        slide = prs.slides.add_slide(blank)

        if kind == "cover":
            bg = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
            )
            bg.fill.solid()
            bg.fill.fore_color.rgb = C_NAVY
            bg.line.fill.background()

            accent = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.0), Inches(0.12), Inches(2.6)
            )
            accent.fill.solid()
            accent.fill.fore_color.rgb = C_TEAL
            accent.line.fill.background()

            tb = slide.shapes.add_textbox(Inches(1.15), Inches(2.0), Inches(11.0), Inches(1.5))
            tf = tb.text_frame
            tf.word_wrap = True
            p0 = tf.paragraphs[0]
            p0.text = copy["kicker"]
            p0.font.name = font_name
            p0.font.size = Pt(11)
            p0.font.bold = True
            p0.font.color.rgb = C_LIGHT_BLUE

            p1 = tf.add_paragraph()
            p1.text = f"{company_name} ({ticker})" if ticker else company_name
            p1.font.name = font_name
            p1.font.size = Pt(32)
            p1.font.bold = True
            p1.font.color.rgb = C_WHITE

            meta = slide.shapes.add_textbox(Inches(1.15), Inches(3.85), Inches(11.0), Inches(1.0))
            mp = meta.text_frame.paragraphs[0]
            mp.text = (
                f"Market: {market}  |  Accounting Standard: {acct_std}  |  "
                f"Latest FY End: {fy_end}  |  Currency: {currency}"
            )
            mp.font.name = font_name
            mp.font.size = Pt(12)
            mp.font.color.rgb = C_LIGHT_BLUE

            ft = slide.shapes.add_textbox(Inches(1.15), Inches(6.6), Inches(11.0), Inches(0.4))
            fp = ft.text_frame.paragraphs[0]
            fp.text = copy["footer"]
            fp.font.name = font_name
            fp.font.size = Pt(9)
            fp.font.color.rgb = C_LINE
            continue

        _add_header_footer(
            slide,
            chapter=company_name,
            title=copy[kind],
            page_num=page_num,
            total_pages=total_pages,
            font_name=font_name,
            footer_text=copy["footer"],
        )

        if kind == "exec":
            rev_vals = series.get("net_sales") or []
            divisor, unit_lbl = _scale_for_currency(currency, rev_vals)
            cards = kpis[:6]
            for idx, item in enumerate(cards):
                col = idx % 3
                row = idx // 3
                x = Inches(0.55 + col * 4.15)
                y = Inches(1.35 + row * 2.55)
                card = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.93), Inches(2.25)
                )
                card.fill.solid()
                card.fill.fore_color.rgb = C_PAPER
                card.line.color.rgb = C_LINE
                card.line.width = Pt(0.75)

                is_ratio = _is_ratio_kpi(item)
                val_str = _fmt_num(item.get("value"), 1.0 if is_ratio else divisor, is_ratio=is_ratio)
                unit_suffix = "" if is_ratio else f" {unit_lbl}"
                yoy = item.get("yoy_change")
                yoy_str = f"YoY: {yoy * 100:+.1f}%" if _is_finite_number(yoy) else "YoY: —"

                ctb = slide.shapes.add_textbox(x + Inches(0.22), y + Inches(0.2), Inches(3.5), Inches(1.85))
                ctf = ctb.text_frame
                ctf.word_wrap = True
                p_lbl = ctf.paragraphs[0]
                p_lbl.text = str(item.get("label") or item.get("metric_key") or "")
                p_lbl.font.name = font_name
                p_lbl.font.size = Pt(11)
                p_lbl.font.bold = True
                p_lbl.font.color.rgb = C_MUTED

                p_val = ctf.add_paragraph()
                p_val.text = f"{val_str}{unit_suffix}"
                p_val.font.name = font_name
                p_val.font.size = Pt(24)
                p_val.font.bold = True
                p_val.font.color.rgb = C_NAVY

                p_sub = ctf.add_paragraph()
                p_sub.text = f"{yoy_str}   |   FY {item.get('period_end') or '—'}"
                p_sub.font.name = font_name
                p_sub.font.size = Pt(9.5)
                p_sub.font.color.rgb = C_BLUE

        elif kind == "trends":
            rev_vals = series.get("net_sales") or []
            ebit_vals = series.get("operating_income") or []
            divisor, unit_lbl = _scale_for_currency(currency, rev_vals)
            period_count = len(periods)

            # Left panel: native clustered column chart (Revenue & Operating Income)
            chart_data = CategoryChartData()
            chart_data.categories = periods
            chart_data.add_series(
                f"Revenue ({unit_lbl})",
                _chart_series_values(rev_vals, period_count, divisor=divisor),
            )
            chart_data.add_series(
                f"Operating Income ({unit_lbl})",
                _chart_series_values(ebit_vals, period_count, divisor=divisor),
            )
            chart = slide.shapes.add_chart(
                XL_CHART_TYPE.COLUMN_CLUSTERED,
                Inches(0.55),
                Inches(1.25),
                Inches(6.0),
                Inches(3.4),
                chart_data,
            ).chart
            chart.has_legend = True
            chart.legend.position = XL_LEGEND_POSITION.BOTTOM
            chart.legend.font.size = Pt(8.5)
            if len(chart.series) >= 2:
                chart.series[0].format.fill.solid()
                chart.series[0].format.fill.fore_color.rgb = C_BLUE
                chart.series[1].format.fill.solid()
                chart.series[1].format.fill.fore_color.rgb = C_TEAL

            # Right panel: native line chart (Operating Margin & ROE)
            om_vals = series.get("operating_margin") or []
            roe_vals = series.get("roe") or []
            m_data = CategoryChartData()
            m_data.categories = periods
            m_data.add_series(
                "Operating Margin (%)",
                _chart_series_values(om_vals, period_count, scale=100.0),
            )
            m_data.add_series(
                "ROE (%)",
                _chart_series_values(roe_vals, period_count, scale=100.0),
            )
            m_chart = slide.shapes.add_chart(
                XL_CHART_TYPE.LINE_MARKERS,
                Inches(6.78),
                Inches(1.25),
                Inches(6.0),
                Inches(3.4),
                m_data,
            ).chart
            m_chart.has_legend = True
            m_chart.legend.position = XL_LEGEND_POSITION.BOTTOM
            m_chart.legend.font.size = Pt(8.5)

            # Bottom wide table
            rows_spec = [
                ("Revenue", "net_sales", False),
                ("Operating Income", "operating_income", False),
                ("Net Income", "net_income", False),
                ("Operating CF", "operating_cf", False),
                ("Free Cash Flow", "fcf", False),
                ("ROE", "roe", True),
            ]
            headers = [f"Metric ({unit_lbl} / %)"] + periods
            table_rows: list[list[str]] = []
            for label, key, is_ratio in rows_spec:
                raw_vals = list(series.get(key) or [])
                vals = raw_vals[:period_count] + [None] * max(0, period_count - len(raw_vals))
                table_rows.append(
                    [label]
                    + [_fmt_num(v, 1.0 if is_ratio else divisor, is_ratio=is_ratio) for v in vals]
                )
            tbl = slide.shapes.add_table(
                len(table_rows) + 1,
                len(headers),
                Inches(0.55),
                Inches(4.82),
                Inches(12.23),
                Inches(2.05),
            ).table
            _style_table(
                tbl,
                headers,
                table_rows,
                font_name=font_name,
                right_cols=set(range(1, len(headers))),
            )

        elif kind == "segments":
            divisor, unit_lbl = _scale_for_currency(currency, series.get("net_sales") or [])
            headers, seg_rows = _build_segment_table(
                segments, fy_end=fy_end, divisor=divisor, unit_lbl=unit_lbl
            )
            if seg_rows:
                tbl = slide.shapes.add_table(
                    len(seg_rows) + 1,
                    len(headers),
                    Inches(0.55),
                    Inches(1.35),
                    Inches(12.23),
                    Inches(min(5.2, 0.45 * (len(seg_rows) + 1))),
                ).table
                _style_table(tbl, headers, seg_rows, font_name=font_name, right_cols={2, 3})

        elif kind == "own_cust":
            if top_holders:
                h_rows = _build_holder_rows(top_holders)
                tbl = slide.shapes.add_table(
                    len(h_rows) + 1, 2, Inches(0.55), Inches(1.35), Inches(5.9), Inches(4.6)
                ).table
                _style_table(tbl, ["Top Shareholders", "Share %"], h_rows, font_name=font_name, right_cols={1})
            if customers:
                c_rows = _build_customer_rows(customers)
                tbl = slide.shapes.add_table(
                    len(c_rows) + 1, 2, Inches(6.85), Inches(1.35), Inches(5.9), Inches(4.6)
                ).table
                _style_table(
                    tbl, ["Major Customers (>=10%)", "Revenue %"], c_rows, font_name=font_name, right_cols={1}
                )

        elif kind == "peers_risk":
            if peer_rows:
                p_rows = []
                for pr in peer_rows[:6]:
                    cur = str(pr.get("currency") or "")
                    div = 1e9 if cur == "JPY" else 1e6
                    unit = "JPY bn" if cur == "JPY" else f"{cur} mn"
                    note = pr.get("exclusion_reason") or ("OK" if pr.get("ebitda_positive") else "—")
                    p_rows.append(
                        [
                            str(pr.get("name") or pr.get("canonical_id")),
                            str(pr.get("accounting_standard") or "—"),
                            f"{_fmt_num(pr.get('net_sales'), div)} {unit}",
                            f"{_fmt_num(pr.get('ebitda'), div)} {unit}",
                            str(note),
                        ]
                    )
                tbl = slide.shapes.add_table(
                    len(p_rows) + 1, 5, Inches(0.55), Inches(1.35), Inches(12.23), Inches(3.2)
                ).table
                _style_table(
                    tbl,
                    ["Peer", "Standard", "Revenue", "EBITDA", "Comps Note"],
                    p_rows,
                    font_name=font_name,
                    right_cols={2, 3},
                )
            flags_list = risk_block.get("observed_flags") or []
            if flags_list:
                rtb = slide.shapes.add_textbox(Inches(0.55), Inches(4.85), Inches(12.23), Inches(1.8))
                rtf = rtb.text_frame
                rtf.word_wrap = True
                rp = rtf.paragraphs[0]
                rp.text = f"Observed Risk Flags: {', '.join(str(f) for f in flags_list)}"
                rp.font.name = font_name
                rp.font.size = Pt(11)
                rp.font.bold = True
                rp.font.color.rgb = C_AMBER

        elif kind == "sources":
            s_rows = _build_source_rows(sources)
            if s_rows:
                tbl = slide.shapes.add_table(
                    len(s_rows) + 1, 3, Inches(0.55), Inches(1.3), Inches(12.23), Inches(3.4)
                ).table
                _style_table(tbl, ["Filing Type", "Date / Period", "Stable Evidence URL"], s_rows, font_name=font_name)

            om_tb = slide.shapes.add_textbox(Inches(0.55), Inches(4.95), Inches(12.23), Inches(1.9))
            om_tf = om_tb.text_frame
            om_tf.word_wrap = True
            p_om = om_tf.paragraphs[0]
            p_om.text = "Omissions & Quality Disclosures (Value Basis: latest_corrected)"
            p_om.font.name = font_name
            p_om.font.size = Pt(10.5)
            p_om.font.bold = True
            p_om.font.color.rgb = C_NAVY
            for o in omissions[:6]:
                op = om_tf.add_paragraph()
                op.text = f"• {o.get('section')}: {o.get('reason')}"
                op.font.name = font_name
                op.font.size = Pt(9)
                op.font.color.rgb = C_MUTED
            for qf in quality_flags[:4]:
                qp = om_tf.add_paragraph()
                qp.text = f"• [quality_flag:{qf.get('code')}] {qf.get('message')}"
                qp.font.name = font_name
                qp.font.size = Pt(9)
                qp.font.color.rgb = C_AMBER

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render PPTX deck from get_company_deck_data JSON.")
    parser.add_argument("input_json", type=pathlib.Path, help="Path to MCP JSON output")
    parser.add_argument("output_pptx", type=pathlib.Path, help="Destination .pptx path")
    parser.add_argument("--lang", choices=["ja", "en", "zh"], default="en")
    args = parser.parse_args(argv)
    payload = json.loads(args.input_json.read_text(encoding="utf-8"))
    render_deck(payload, args.output_pptx, lang=args.lang)
    print(f"OK: generated {args.output_pptx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
