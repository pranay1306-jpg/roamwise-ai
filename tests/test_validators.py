"""Unit tests for input validation and advisory warnings."""

from datetime import date, timedelta

from utils.validators import get_budget_warnings, validate_trip_inputs


def test_valid_trip_input():
    start = date.today() + timedelta(days=20)
    end = start + timedelta(days=4)
    req, errors = validate_trip_inputs(
        origin="Bengaluru, India",
        destination="Kyoto, Japan",
        start_date=start,
        end_date=end,
        travelers=2,
        total_budget_usd=2500,
        travel_style="Balanced",
        interests=["Culture", "Local Food"],
        food_preferences="Vegetarian",
        accommodation_pref="Mid-Range Hotel",
        special_notes="Prefer morning temple walks.",
    )
    assert errors == []
    assert req is not None
    assert req.duration_days == 5
    assert req.nights == 4


def test_invalid_inputs_rejected():
    start = date.today() + timedelta(days=10)
    # Reversed dates, same origin/dest, empty interests
    req, errors = validate_trip_inputs(
        origin="Paris",
        destination="paris",
        start_date=start,
        end_date=start - timedelta(days=2),
        travelers=0,
        total_budget_usd=50,
        travel_style="Balanced",
        interests=[],
        food_preferences="No Restrictions",
        accommodation_pref="Budget Hotel",
    )
    assert req is None
    assert len(errors) >= 4


def test_excessive_duration_rejected():
    start = date.today() + timedelta(days=5)
    end = start + timedelta(days=30)
    req, errors = validate_trip_inputs(
        origin="London",
        destination="Lisbon",
        start_date=start,
        end_date=end,
        travelers=2,
        total_budget_usd=3000,
        travel_style="Balanced",
        interests=["Culture"],
        food_preferences="No Restrictions",
        accommodation_pref="Mid-Range Hotel",
    )
    assert req is None
    assert any("maximum" in e.lower() for e in errors)


def test_tight_budget_warning():
    start = date.today() + timedelta(days=10)
    req, errors = validate_trip_inputs(
        origin="Mumbai",
        destination="Goa",
        start_date=start,
        end_date=start + timedelta(days=9),
        travelers=4,
        total_budget_usd=400,
        travel_style="Budget Backpacker",
        interests=["Nature"],
        food_preferences="No Restrictions",
        accommodation_pref="Hostel / Guesthouse",
    )
    assert not errors and req is not None
    warnings = get_budget_warnings(req)
    assert any("tight" in w.lower() for w in warnings)
