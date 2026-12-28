"""Deterministic budget estimation and optimization tools.

Used both directly by the Python backend / Demo Engine and exposed as
Google ADK FunctionTools for the BudgetOptimizationAgent.
"""

from __future__ import annotations

from utils.schemas import BudgetBreakdown, BudgetCategory

# Relative regional cost multipliers (1.0 = moderate global baseline)
REGION_COST_MULTIPLIERS: dict[str, float] = {
    "kyoto": 1.15,
    "tokyo": 1.25,
    "japan": 1.20,
    "lisbon": 0.95,
    "portugal": 0.92,
    "bali": 0.62,
    "indonesia": 0.60,
    "paris": 1.35,
    "france": 1.28,
    "london": 1.40,
    "united kingdom": 1.35,
    "reykjavik": 1.55,
    "iceland": 1.55,
    "jaipur": 0.50,
    "kerala": 0.52,
    "india": 0.50,
    "goa": 0.55,
    "bangkok": 0.60,
    "thailand": 0.62,
    "chiang mai": 0.52,
    "rome": 1.15,
    "florence": 1.12,
    "italy": 1.15,
    "barcelona": 1.08,
    "spain": 1.02,
    "mexico city": 0.72,
    "oaxaca": 0.65,
    "mexico": 0.70,
    "new york": 1.55,
    "san francisco": 1.50,
    "vancouver": 1.25,
    "cape town": 0.72,
    "marrakech": 0.65,
    "prague": 0.82,
    "budapest": 0.78,
    "seoul": 1.05,
    "singapore": 1.32,
    "sydney": 1.35,
    "queenstown": 1.30,
    "amsterdam": 1.30,
    "swiss": 1.65,
    "zurich": 1.65,
    "vietnam": 0.50,
    "hanoi": 0.50,
    "da nang": 0.52,
    "costa rica": 0.92,
    "peru": 0.68,
    "cusco": 0.68,
}

# Nightly base room rate per 2 guests (USD) before regional multiplier
ACCOMMODATION_NIGHTLY_USD: dict[str, float] = {
    "hostel / guesthouse": 42.0,
    "boutique eco-lodge": 115.0,
    "budget hotel": 78.0,
    "mid-range hotel": 145.0,
    "serviced apartment": 135.0,
    "resort / luxury stay": 310.0,
}

# Daily food cost per person (USD) before regional multiplier
FOOD_DAILY_USD: dict[str, float] = {
    "budget backpacker": 22.0,
    "eco & slow travel": 36.0,
    "cultural immersion": 42.0,
    "balanced": 45.0,
    "adventure & outdoors": 38.0,
    "comfort explorer": 62.0,
    "culinary focus": 78.0,
    "luxury escape": 115.0,
}

# Daily activity cost per person (USD) before regional multiplier
ACTIVITY_DAILY_USD: dict[str, float] = {
    "budget backpacker": 15.0,
    "eco & slow travel": 25.0,
    "cultural immersion": 36.0,
    "balanced": 35.0,
    "adventure & outdoors": 48.0,
    "comfort explorer": 52.0,
    "culinary focus": 55.0,
    "luxury escape": 95.0,
}


def get_region_multiplier(destination: str) -> float:
    """Estimate regional relative cost multiplier from destination name."""
    dest_lower = destination.lower()
    for key, mult in REGION_COST_MULTIPLIERS.items():
        if key in dest_lower:
            return mult
    return 1.0


def _estimate_intercity_transport(origin: str, destination: str, travelers: int, multiplier: float) -> float:
    """Estimate indicative round-trip transport cost (NOT a live fare quote)."""
    origin_l = origin.lower().strip()
    dest_l = destination.lower().strip()

    # Rough heuristic: domestic / regional vs. international long-haul
    same_country_hints = [
        ("delhi", "jaipur", 45.0),
        ("mumbai", "goa", 95.0),
        ("bengaluru", "kerala", 85.0),
        ("bengaluru", "kochi", 85.0),
        ("tokyo", "kyoto", 185.0),
        ("osaka", "kyoto", 20.0),
        ("london", "paris", 145.0),
        ("madrid", "barcelona", 95.0),
        ("new york", "boston", 90.0),
        ("rome", "florence", 75.0),
        ("lisbon", "porto", 55.0),
    ]
    for a, b, fare in same_country_hints:
        if (a in origin_l and b in dest_l) or (b in origin_l and a in dest_l):
            return round(fare * travelers, 2)

    # Heuristic fallback
    if any(tok in origin_l for tok in dest_l.split(",")):
        per_person = 120.0
    elif multiplier <= 0.65:
        per_person = 380.0
    elif multiplier >= 1.30:
        per_person = 640.0
    else:
        per_person = 480.0

    return round(per_person * travelers, 2)


def build_budget_breakdown(
    origin: str,
    destination: str,
    duration_days: int,
    travelers: int,
    total_budget_usd: float,
    travel_style: str = "Balanced",
    accommodation_pref: str = "Mid-Range Hotel",
) -> BudgetBreakdown:
    """Compute a complete, transparent, deterministic budget estimate."""
    days = max(1, int(duration_days))
    nights = max(1, days - 1) if days > 1 else 1
    pax = max(1, int(travelers))
    budget = max(100.0, float(total_budget_usd))

    mult = get_region_multiplier(destination)
    style_key = travel_style.lower().strip()
    accom_key = accommodation_pref.lower().strip()

    nightly_rate = ACCOMMODATION_NIGHTLY_USD.get(accom_key, 145.0) * mult
    rooms = max(1, (pax + 1) // 2)
    accom_est = nightly_rate * nights * rooms

    food_daily = FOOD_DAILY_USD.get(style_key, 45.0) * mult
    food_est = food_daily * days * pax

    act_daily = ACTIVITY_DAILY_USD.get(style_key, 35.0) * mult
    act_est = act_daily * days * pax

    local_transit_est = (9.5 * mult) * days * pax
    intercity_est = _estimate_intercity_transport(origin, destination, pax, mult)
    raw_subtotal = intercity_est + accom_est + food_est + act_est + local_transit_est
    buffer_est = raw_subtotal * 0.08
    raw_total = raw_subtotal + buffer_est

    saving_suggestions: list[str] = []

    # If significantly over budget, apply realistic optimization levers while reporting honestly
    if raw_total > budget:
        gap = raw_total - budget
        saving_suggestions.append(
            f"Initial comfort estimate exceeded target by ~${gap:,.0f}; optimized allocations below."
        )
        # Scale down discretionary levers first (accommodation, food, activities)
        target_ratio = max(0.45, (budget * 0.96) / raw_total)
        accom_est *= min(1.0, target_ratio * 0.95)
        food_est *= min(1.0, target_ratio)
        act_est *= min(1.0, target_ratio * 0.90)
        local_transit_est *= min(1.0, max(0.70, target_ratio))
        intercity_est *= min(1.0, max(0.75, target_ratio * 1.05))
        subtotal = intercity_est + accom_est + food_est + act_est + local_transit_est
        buffer_est = max(0.0, subtotal * 0.06)

        saving_suggestions.extend([
            "Choose well-rated guesthouses, boutique hostels, or transit-connected neighborhoods outside the historic core.",
            "Swap 1–2 sit-down dinners per day for local markets, bakery lunches, or neighborhood eateries.",
            "Bundle museum passes and prioritize free walking districts, temples, and public viewpoints.",
            "Use regional rail/metro day passes and book intercity legs early for lower indicative fares.",
        ])
    else:
        headroom = budget - raw_total
        saving_suggestions.extend([
            f"Estimated plan sits ~${headroom:,.0f} under your ceiling, leaving room for souvenirs or a special experience.",
            "Use multi-day transit smart cards instead of point-to-point rideshares to keep local transit under 6%.",
            "Visit flagship attractions during off-peak or free-entry windows to avoid surge pricing and crowds.",
        ])

    items = [
        ("Transportation", round(intercity_est, 2), "Indicative round-trip intercity transit estimate (verify live fares)."),
        ("Accommodation", round(accom_est, 2), f"~{rooms} room(s) × {nights} night(s) matching '{accommodation_pref}'."),
        ("Food & Dining", round(food_est, 2), f"Daily meals, cafes, and local specialties for {pax} traveler(s)."),
        ("Activities & Entry", round(act_est, 2), "Guided experiences, museums, parks, and cultural passes."),
        ("Local Transit", round(local_transit_est, 2), "Metro, buses, trams, ferries, and occasional short transfers."),
        ("Buffer / Misc", round(buffer_est, 2), "Contingency cushion for tips, lockers, SIM/eSIM, or surprises."),
    ]

    total_est = round(sum(val for _, val, _ in items), 2)
    categories = [
        BudgetCategory(
            category=name,
            estimated_usd=val,
            share_pct=round((val / total_est * 100.0) if total_est > 0 else 0.0, 1),
            per_person_usd=round(val / pax, 2),
            notes=note,
        )
        for name, val, note in items
    ]

    remaining = round(budget - total_est, 2)
    util_pct = round((total_est / budget * 100.0) if budget > 0 else 0.0, 1)

    return BudgetBreakdown(
        user_budget_usd=round(budget, 2),
        total_estimated_usd=total_est,
        remaining_or_over_usd=remaining,
        within_budget=total_est <= budget,
        utilization_pct=util_pct,
        categories=categories,
        daily_estimated_usd=round(total_est / days, 2),
        per_person_total_usd=round(total_est / pax, 2),
        saving_suggestions=saving_suggestions,
    )


# -------------------------------------------------------------------------
# Google ADK FunctionTool wrappers (plain JSON-serializable dict returns)
# -------------------------------------------------------------------------

def calculate_trip_budget(
    origin: str,
    destination: str,
    duration_days: int,
    travelers: int,
    total_budget_usd: float,
    travel_style: str = "Balanced",
    accommodation_pref: str = "Mid-Range Hotel",
) -> dict:
    """Estimate a categorized travel budget and check feasibility against target budget.

    All returned numbers are indicative planning estimates, never confirmed booking quotes.

    Args:
        origin: Departure city or region.
        destination: Target destination city or region.
        duration_days: Total trip duration in days.
        travelers: Number of travelers.
        total_budget_usd: Total budget ceiling in USD for all travelers combined.
        travel_style: Traveler style (e.g. Balanced, Budget Backpacker, Luxury Escape).
        accommodation_pref: Accommodation preference (e.g. Mid-Range Hotel, Hostel / Guesthouse).

    Returns:
        Dictionary containing category-level estimated USD costs, share percentages,
        whether the estimate fits the target budget, and saving suggestions.
    """
    breakdown = build_budget_breakdown(
        origin=origin,
        destination=destination,
        duration_days=duration_days,
        travelers=travelers,
        total_budget_usd=total_budget_usd,
        travel_style=travel_style,
        accommodation_pref=accommodation_pref,
    )
    return breakdown.model_dump()


def suggest_budget_adjustments(
    destination: str,
    total_budget_usd: float,
    estimated_total_usd: float,
    travelers: int,
    duration_days: int,
) -> dict:
    """Suggest actionable cost-reduction or reallocation levers based on budget delta.

    Args:
        destination: Target destination.
        total_budget_usd: User's target budget in USD.
        estimated_total_usd: Current estimated total trip cost in USD.
        travelers: Number of travelers.
        duration_days: Duration of the trip in days.

    Returns:
        Dictionary with budget delta, status, and prioritized optimization levers.
    """
    delta = round(float(total_budget_usd) - float(estimated_total_usd), 2)
    per_day_target = round(float(total_budget_usd) / max(1, duration_days) / max(1, travelers), 2)

    if delta >= 0:
        status = "within_budget"
        levers = [
            f"Retain ${min(delta, round(total_budget_usd * 0.08, 2)):,.0f} as an emergency/flex buffer.",
            f"You have ~${delta:,.0f} headroom to upgrade one signature sustainable experience in {destination}.",
            "Keep using public transit passes and neighborhood markets to maintain value.",
        ]
    else:
        over = abs(delta)
        status = "over_budget"
        levers = [
            f"Reduce accommodation cost first (aim to trim ~${over * 0.45:,.0f} via guesthouses or transit-hub neighborhoods).",
            f"Shift 40% of paid attractions to free walking routes, parks, and public galleries (~${over * 0.25:,.0f}).",
            f"Prefer local lunch specials and street/market dining (~${over * 0.20:,.0f}).",
            f"Use regional rail/metro passes rather than private transfers (~${over * 0.10:,.0f}).",
        ]

    return {
        "status": status,
        "budget_delta_usd": delta,
        "target_per_person_per_day_usd": per_day_target,
        "recommended_levers": levers,
    }
