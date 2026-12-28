"""Publication-quality PDF itinerary exporter built with fpdf2."""

from __future__ import annotations

import unicodedata

from fpdf import FPDF

from utils.currency import (
    ExchangeRateSnapshot,
    format_date_in,
    format_money,
    get_exchange_rates,
)
from utils.schemas import TravelPlanResult

# Brand colors (RGB) matching the RoamWise AI Dark Navy & Soft Cream palette
NAVY = (11, 19, 43)
NAVY_MID = (24, 38, 72)
GOLD = (212, 168, 83)
TEAL = (68, 148, 138)
CREAM = (247, 243, 235)
CHARCOAL = (32, 38, 52)
MUTED = (102, 112, 133)
BORDER = (218, 214, 205)


def _safe_text(value: str | object) -> str:
    """Convert text safely to Latin-1 compatible string for core PDF fonts."""
    text = str(value or "")
    replacements = {
        "\u2013": "-",
        "\u2014": " - ",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u2026": "...",
        "\u00a0": " ",
        "\u20b9": "INR ",
        "\u20ac": "EUR ",
        "\u00a3": "GBP ",
        "\u00a5": "JPY ",
        "\u2192": "->",
        "\u00d7": "x",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    # Strip remaining accents / non-latin-1 glyphs gracefully
    normalized = unicodedata.normalize("NFKD", text)
    return normalized.encode("latin-1", "ignore").decode("latin-1")


class RoamWisePDF(FPDF):
    """Custom PDF template with branded header & footer."""

    def __init__(self, trip_title: str) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.trip_title = _safe_text(trip_title)
        self.set_auto_page_break(auto=True, margin=18)

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_fill_color(*NAVY)
        self.rect(0, 0, 210, 12, "F")
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*GOLD)
        self.set_xy(14, 3.2)
        self.cell(60, 5, "ROAMWISE AI", border=0)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(240, 235, 225)
        self.set_xy(80, 3.2)
        self.cell(116, 5, self.trip_title[:75], border=0, align="R")
        self.ln(12)

    def footer(self) -> None:
        self.set_y(-13)
        self.set_draw_color(*BORDER)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(*MUTED)
        self.set_xy(14, -11)
        self.cell(
            135,
            6,
            "Estimates only - not confirmed booking prices or live availability.",
            border=0,
        )
        self.set_xy(155, -11)
        self.cell(41, 6, f"Page {self.page_no()}", border=0, align="R")


def _section_heading(pdf: RoamWisePDF, title: str) -> None:
    pdf.ln(3)
    if pdf.get_y() > 255:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 8, _safe_text(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.6)
    y = pdf.get_y()
    pdf.line(14, y, 62, y)
    pdf.set_line_width(0.2)
    pdf.ln(3)


def generate_itinerary_pdf(
    plan: TravelPlanResult,
    currency: str = "INR",
    fx_snapshot: ExchangeRateSnapshot | None = None,
    date_format: str = "DD-MM-YYYY",
) -> bytes:
    """Render a TravelPlanResult into polished PDF bytes ready for download."""
    snap = fx_snapshot or get_exchange_rates()
    code = (currency or "INR").upper()

    def _m(usd: float, dec: int = 0) -> str:
        return format_money(usd, currency=code, snapshot=snap, decimals=dec, for_pdf=True)

    pdf = RoamWisePDF(plan.title)
    pdf.set_margins(14, 16, 14)
    pdf.add_page()

    # Hero Cover Banner
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 62, "F")
    pdf.set_fill_color(*GOLD)
    pdf.rect(0, 62, 210, 2.2, "F")

    pdf.set_xy(14, 12)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*GOLD)
    mode_tag = "LIVE GOOGLE ADK" if plan.mode == "live_adk" else "DEMO MODE SAMPLE"
    pdf.cell(182, 5, f"ROAMWISE AI  |  MULTI-AGENT TRAVEL BRIEF  |  {mode_tag}", new_x="LMARGIN", new_y="NEXT")

    pdf.set_xy(14, 21)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(248, 244, 236)
    pdf.multi_cell(182, 9.5, _safe_text(plan.title))

    pdf.set_x(14)
    pdf.set_font("Helvetica", "I", 10.5)
    pdf.set_text_color(214, 222, 236)
    pdf.multi_cell(182, 6, _safe_text(plan.tagline))

    pdf.set_y(70)

    # Key Snapshot Cards
    card_w = 43.5
    gap = 2.6
    metrics = [
        ("ROUTE", f"{plan.request.origin[:14]} -> {plan.request.destination[:14]}"),
        ("DATES", f"{format_date_in(plan.request.start_date, date_format)} ({plan.request.duration_days}d)"),
        ("BUDGET EST.", f"{_m(plan.budget_breakdown.total_estimated_usd)} / {_m(plan.request.total_budget_usd)}"),
        ("ECO / REVIEW", f"Eco {plan.sustainability_plan.eco_score}/100  |  QA {plan.review_report.overall_score}/100"),
    ]
    start_x = 14
    y_cards = pdf.get_y()
    for idx, (label, val) in enumerate(metrics):
        x = start_x + idx * (card_w + gap)
        pdf.set_fill_color(*CREAM)
        pdf.set_draw_color(*BORDER)
        pdf.rect(x, y_cards, card_w, 16, "FD")
        pdf.set_xy(x + 2.5, y_cards + 2.5)
        pdf.set_font("Helvetica", "B", 6.8)
        pdf.set_text_color(*MUTED)
        pdf.cell(card_w - 5, 4, _safe_text(label))
        pdf.set_xy(x + 2.5, y_cards + 7.5)
        pdf.set_font("Helvetica", "B", 8.2)
        pdf.set_text_color(*NAVY)
        pdf.cell(card_w - 5, 5.5, _safe_text(val)[:28])
    pdf.set_y(y_cards + 21)

    # Executive Overview
    _section_heading(pdf, "Trip Overview")
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*CHARCOAL)
    pdf.multi_cell(0, 5.2, _safe_text(plan.overview))

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*NAVY_MID)
    pdf.cell(
        0,
        5.5,
        _safe_text(
            f"Travelers: {plan.request.travelers}   |   Style: {plan.request.travel_style}   |   "
            f"Stay: {plan.request.accommodation_pref}   |   Dining: {plan.request.food_preferences}"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # Budget Summary Table
    _section_heading(pdf, "Estimated Budget Breakdown")
    pdf.set_fill_color(*NAVY_MID)
    pdf.set_text_color(248, 244, 236)
    pdf.set_font("Helvetica", "B", 8.5)
    col_widths = [44, 34, 20, 34, 50]
    headers = ["Category", f"Estimated ({code})", "Share", f"Per Person ({code})", "Notes"]
    for w, h in zip(col_widths, headers):
        pdf.cell(w, 7, h, border=0, fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 8.0)
    for i, cat in enumerate(plan.budget_breakdown.categories):
        fill = i % 2 == 1
        pdf.set_fill_color(*CREAM)
        pdf.set_text_color(*CHARCOAL)
        row = [
            cat.category,
            _m(cat.estimated_usd),
            f"{cat.share_pct:.1f}%",
            _m(cat.per_person_usd),
            _safe_text(cat.notes)[:40],
        ]
        for w, val in zip(col_widths, row):
            pdf.cell(w, 6.5, _safe_text(val), border=0, fill=fill)
        pdf.ln()

    pdf.set_fill_color(234, 226, 208)
    pdf.set_font("Helvetica", "B", 8.4)
    pdf.set_text_color(*NAVY)
    status_note = "Within Budget" if plan.budget_breakdown.within_budget else "Adjusted - Review"
    pdf.cell(44, 7, "Total Estimated", fill=True)
    pdf.cell(34, 7, _m(plan.budget_breakdown.total_estimated_usd), fill=True)
    pdf.cell(20, 7, f"{plan.budget_breakdown.utilization_pct:.1f}%", fill=True)
    pdf.cell(34, 7, _m(plan.budget_breakdown.per_person_total_usd), fill=True)
    pdf.cell(50, 7, status_note, fill=True)
    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 7.3)
    pdf.set_text_color(*MUTED)
    pdf.set_x(14)
    pdf.multi_cell(182, 3.8, _safe_text(snap.disclaimer(code)), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Day-by-Day Itinerary
    _section_heading(pdf, "Day-by-Day Itinerary")
    for day in plan.days:
        if pdf.get_y() > 235:
            pdf.add_page()
        pdf.set_fill_color(*NAVY)
        pdf.set_text_color(*GOLD)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(
            0,
            7.5,
            _safe_text(f"  Day {day.day_number}  |  {format_date_in(day.date_str, date_format)}  -  {day.theme}"),
            fill=True,
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.set_fill_color(*CREAM)
        pdf.set_text_color(*MUTED)
        pdf.set_font("Helvetica", "I", 8.3)
        pdf.cell(
            0,
            5.5,
            _safe_text(
                f"  Focus: {day.neighborhood_focus}   |   Est. Daily Spend: {_m(day.daily_estimated_cost_usd)}   |   Est. Walk: {day.walking_distance_km:.1f} km"
            ),
            fill=True,
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.ln(1.5)

        for block in day.blocks:
            if pdf.get_y() > 260:
                pdf.add_page()
            pdf.set_font("Helvetica", "B", 8.8)
            pdf.set_text_color(*TEAL)
            pdf.cell(
                0,
                5,
                _safe_text(f"{block.slot.upper()} ({block.time_range})  -  {block.title}  [~{_m(block.estimated_cost_usd)}]"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font("Helvetica", "", 8.4)
            pdf.set_text_color(*CHARCOAL)
            pdf.set_x(14)
            pdf.multi_cell(182, 4.4, _safe_text(block.description), new_x="LMARGIN", new_y="NEXT")
            meta_parts = [f"Location: {block.location}", f"Transit: {block.transit_tip}"]
            if block.dining_suggestion:
                meta_parts.append(f"Dining: {block.dining_suggestion}")
            pdf.set_font("Helvetica", "I", 7.8)
            pdf.set_text_color(*MUTED)
            pdf.set_x(14)
            pdf.multi_cell(182, 4, _safe_text(" | ".join(meta_parts)), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.2)
        pdf.ln(2.5)

    # Sustainability & Tips
    _section_heading(pdf, "Sustainability Highlights & Travel Tips")
    pdf.set_font("Helvetica", "", 8.8)
    pdf.set_text_color(*CHARCOAL)
    pdf.set_x(14)
    pdf.multi_cell(182, 4.8, _safe_text(plan.sustainability_plan.carbon_saving_note), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1.5)
    for tip in (plan.sustainability_plan.responsible_travel_tips[:3] + plan.travel_tips[:5]):
        if pdf.get_y() > 268:
            pdf.add_page()
        pdf.set_x(16)
        pdf.multi_cell(180, 4.6, _safe_text(f"- {tip}"), new_x="LMARGIN", new_y="NEXT")

    # Reviewer QA Summary
    _section_heading(pdf, "Quality Review Summary")
    pdf.set_font("Helvetica", "", 8.8)
    pdf.set_text_color(*CHARCOAL)
    pdf.set_x(14)
    pdf.multi_cell(
        182,
        4.8,
        _safe_text(
            f"Score: {plan.review_report.overall_score}/100 | "
            f"Budget Consistent: {'Yes' if plan.review_report.budget_consistent else 'Needs Review'} | "
            f"Distance Feasible: {'Yes' if plan.review_report.distance_feasible else 'Check'} | "
            f"{plan.review_report.summary}"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    output = pdf.output()
    return bytes(output) if not isinstance(output, (bytes, bytearray)) else bytes(output)
