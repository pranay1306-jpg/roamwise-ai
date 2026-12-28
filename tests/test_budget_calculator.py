"""Unit tests for deterministic budget calculator and ADK tool wrappers."""

from tools.budget_calculator import (
    build_budget_breakdown,
    calculate_trip_budget,
    suggest_budget_adjustments,
)


def test_budget_breakdown_consistency():
    bb = build_budget_breakdown(
        origin="Bengaluru, India",
        destination="Jaipur, India",
        duration_days=4,
        travelers=2,
        total_budget_usd=1800,
        travel_style="Cultural Immersion",
        accommodation_pref="Mid-Range Hotel",
    )
    cat_sum = round(sum(c.estimated_usd for c in bb.categories), 2)
    assert abs(cat_sum - bb.total_estimated_usd) < 0.05
    assert len(bb.categories) == 6
    assert bb.within_budget is True
    assert "not confirmed" in bb.disclaimer.lower()


def test_over_budget_optimization():
    bb = build_budget_breakdown(
        origin="New York, USA",
        destination="Reykjavik, Iceland",
        duration_days=7,
        travelers=2,
        total_budget_usd=900,
        travel_style="Luxury Escape",
        accommodation_pref="Resort / Luxury Stay",
    )
    assert len(bb.saving_suggestions) >= 3
    assert "exceeded" in bb.saving_suggestions[0].lower()


def test_adk_tool_wrappers_return_json_dicts():
    res = calculate_trip_budget(
        origin="London",
        destination="Lisbon",
        duration_days=5,
        travelers=2,
        total_budget_usd=2200,
        travel_style="Balanced",
        accommodation_pref="Mid-Range Hotel",
    )
    assert isinstance(res, dict)
    assert "total_estimated_usd" in res
    assert "categories" in res

    adj = suggest_budget_adjustments(
        destination="Lisbon",
        total_budget_usd=2200,
        estimated_total_usd=2600,
        travelers=2,
        duration_days=5,
    )
    assert adj["status"] == "over_budget"
    assert adj["budget_delta_usd"] == -400.0
    assert len(adj["recommended_levers"]) >= 3
