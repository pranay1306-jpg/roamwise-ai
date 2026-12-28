"""Unit tests for SQLite TripStorage and styled PDF export."""

from datetime import date, timedelta

from database.storage import TripStorage
from tools.pdf_export import generate_itinerary_pdf
from utils.schemas import TripRequest
from workflows.demo_engine import generate_demo_travel_plan


def _sample_request(dest: str = "Kyoto, Japan") -> TripRequest:
    start = date.today() + timedelta(days=30)
    return TripRequest(
        origin="Bengaluru, India",
        destination=dest,
        start_date=start,
        end_date=start + timedelta(days=3),
        travelers=2,
        total_budget_usd=2400,
        travel_style="Eco & Slow Travel",
        interests=["Culture", "Local Food", "Nature"],
        food_preferences="Vegetarian",
        accommodation_pref="Boutique Eco-Lodge",
    )


def test_storage_crud_roundtrip(tmp_path):
    db_file = tmp_path / "test_roamwise.db"
    storage = TripStorage(db_file)
    assert storage.count_trips() == 0

    plan = generate_demo_travel_plan(_sample_request("Kyoto, Japan"))
    storage.save_trip(plan)
    assert storage.count_trips() == 1

    rows = storage.list_trips()
    assert len(rows) == 1
    assert rows[0]["plan_id"] == plan.plan_id

    loaded = storage.get_trip(plan.plan_id)
    assert loaded is not None
    assert loaded.title == plan.title
    assert loaded.request.destination == plan.request.destination
    assert len(loaded.days) == 4

    deleted = storage.delete_trip(plan.plan_id)
    assert deleted is True
    assert storage.count_trips() == 0
    assert storage.get_trip(plan.plan_id) is None


def test_pdf_export_handles_unicode_and_produces_valid_pdf():
    plan = generate_demo_travel_plan(_sample_request("Lisbon, Portugal"))
    # Inject tricky Unicode characters into title/overview to verify safe encoding
    plan.title = "4-Day Café & Azulejo Journey — Lisbon € / ₹100 → Sunset"
    plan.overview = "São Jorge views, Príncipe Real gardens, and “slow” transit."

    pdf_bytes = generate_itinerary_pdf(plan)
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 2500
