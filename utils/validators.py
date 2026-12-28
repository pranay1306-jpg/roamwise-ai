"""Input validation helpers for RoamWise AI."""

from __future__ import annotations

from datetime import date

from utils.schemas import TripRequest


MAX_TRIP_DAYS = 21
MIN_BUDGET_PER_PERSON_PER_DAY = 25.0


def validate_trip_inputs(
    origin: str,
    destination: str,
    start_date: date,
    end_date: date,
    travelers: int,
    total_budget_usd: float,
    travel_style: str,
    interests: list[str],
    food_preferences: str,
    accommodation_pref: str,
    special_notes: str = "",
) -> tuple[TripRequest | None, list[str]]:
    """Validate raw UI/API inputs and return (TripRequest, errors)."""
    errors: list[str] = []

    origin_clean = (origin or "").strip()
    dest_clean = (destination or "").strip()

    if len(origin_clean) < 2:
        errors.append("Starting location must be at least 2 characters.")
    if len(dest_clean) < 2:
        errors.append("Destination must be at least 2 characters.")
    if origin_clean and dest_clean and origin_clean.lower() == dest_clean.lower():
        errors.append("Destination should be different from your starting location.")

    if end_date < start_date:
        errors.append("End date cannot be earlier than start date.")
    else:
        duration_days = (end_date - start_date).days + 1
        if duration_days > MAX_TRIP_DAYS:
            errors.append(
                f"Trip duration ({duration_days} days) exceeds the supported maximum of {MAX_TRIP_DAYS} days."
            )

    if travelers < 1 or travelers > 20:
        errors.append("Number of travelers must be between 1 and 20.")

    if total_budget_usd < 100 or total_budget_usd > 200000:
        errors.append("Total budget must be between $100 and $200,000 USD.")

    if not interests:
        errors.append("Please select at least one interest or activity.")

    if errors:
        return None, errors

    try:
        req = TripRequest(
            origin=origin_clean,
            destination=dest_clean,
            start_date=start_date,
            end_date=end_date,
            travelers=int(travelers),
            total_budget_usd=float(total_budget_usd),
            travel_style=travel_style,
            interests=list(dict.fromkeys(interests)),
            food_preferences=food_preferences,
            accommodation_pref=accommodation_pref,
            special_notes=(special_notes or "").strip()[:600],
        )
    except Exception as exc:
        return None, [f"Invalid trip input: {exc}"]

    return req, []


def get_budget_warnings(req: TripRequest) -> list[str]:
    """Return non-blocking advisory warnings for tight or unusual trip inputs."""
    warnings: list[str] = []
    per_person_per_day = req.total_budget_usd / (req.travelers * req.duration_days)
    if per_person_per_day < MIN_BUDGET_PER_PERSON_PER_DAY:
        warnings.append(
            f"Your budget averages ${per_person_per_day:.0f}/person/day, which is very tight. "
            "RoamWise AI will prioritize free attractions, hostels, and public transit."
        )
    if req.duration_days == 1:
        warnings.append("Single-day trip selected — transit overhead will consume a larger share of the plan.")
    if req.start_date < date.today():
        warnings.append("Selected start date is in the past; itinerary is generated as a template schedule.")
    return warnings
