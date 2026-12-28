"""Clearly labeled offline Demo Mode engine for exploring RoamWise AI without an API key.

This engine NEVER claims to be live AI execution. It runs deterministic budget math,
curated destination knowledge (or structured regional synthesis for custom destinations),
and emits honest demo-mode metadata stored on every generated TravelPlanResult.
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timedelta
from typing import Callable

from tools.budget_calculator import build_budget_breakdown
from tools.travel_data import find_curated_profile, get_featured_destination_coords
from utils.schemas import (
    ActivitiesAndFood,
    ActivityRecommendation,
    AgentTraceEvent,
    DayPlan,
    DestinationResearch,
    DiningRecommendation,
    HiddenGem,
    MapLocation,
    ReviewIssue,
    ReviewReport,
    SustainabilityPlan,
    TimeBlock,
    TravelerProfile,
    TravelPlanResult,
    TripRequest,
)

ProgressCallback = Callable[[str, str, str], None]


def _classify_budget_tier(per_person_per_day: float) -> str:
    if per_person_per_day < 65:
        return "Ultra-Budget"
    if per_person_per_day < 120:
        return "Value"
    if per_person_per_day < 220:
        return "Mid-Range"
    if per_person_per_day < 380:
        return "Comfort"
    return "Luxury"


def _build_generic_profile(destination: str, interests: list[str], food_pref: str) -> dict:
    """Create a sensible destination template when a custom city isn't in the curated list."""
    lat, lon = get_featured_destination_coords(destination)
    primary = interests[0] if interests else "Culture"
    secondary = interests[1] if len(interests) > 1 else "Local Food"
    return {
        "display": destination,
        "center": (lat, lon),
        "summary": (
            f"{destination} offers an inviting blend of {primary.lower()}, {secondary.lower()}, and "
            f"everyday neighborhood charm. Exploring on foot and using regional public transit lets "
            f"you experience local life at a sustainable, budget-smart pace."
        ),
        "season_note": (
            "Demo Mode Note: Verify historical climate norms, local holidays, and seasonal hours "
            "before finalizing travel dates."
        ),
        "highlights": [
            f"{destination} Historic Core & Civic Square",
            f"Local Heritage Museum & {primary} District",
            f"Scenic Riverfront / Parkland Promenade",
            f"Central Farmers & Artisan Market",
            f"Panoramic Sunset Overlook",
        ],
        "hidden_gems": [
            {"name": f"Old Quarter Backstreets ({destination})", "why_visit": "Independent workshops, neighborhood bakeries, and quiet architecture.", "best_time": "Morning (09:00)", "crowd_level": "Low"},
            {"name": "Botanical Garden & Reading Pavilion", "why_visit": "Restorative green escape favored by residents outside peak tourist loops.", "best_time": "Late Afternoon", "crowd_level": "Low"},
        ],
        "neighborhoods": ["Historic Center", "Arts & Market Quarter", "Waterfront / Park Zone", "University / Cafe District"],
        "advisories": [
            "Confirm current entry requirements, transit card options, and venue opening hours prior to travel.",
            "This offline Demo Mode plan uses representative planning estimates rather than live search grounding.",
        ],
        "activities": [
            {"name": f"{destination} Old Town Walking Loop", "category": primary, "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 2.5, "best_slot": "Morning", "description": f"Orientation stroll connecting landmark plazas and architectural details in {destination}."},
            {"name": "City Heritage & Art Museum", "category": "History", "cost_tier": "Low", "estimated_cost_per_person_usd": 14, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Deep dive into regional history, crafts, and contemporary stories."},
            {"name": "Central Market Tasting & Spice Walk", "category": "Local Food", "cost_tier": "Low", "estimated_cost_per_person_usd": 18, "duration_hours": 2.0, "best_slot": "Afternoon", "description": f"Sample seasonal specialties aligned with your '{food_pref}' preference."},
            {"name": "Green Park & Sunset Viewpoint Trail", "category": "Nature", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 2.0, "best_slot": "Evening", "description": "Unwind along tree-lined paths leading to golden-hour skyline views."},
            {"name": "Local Artisan / Craft Workshop", "category": "Culture", "cost_tier": "Moderate", "estimated_cost_per_person_usd": 32, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Small-group studio session supporting independent neighborhood makers."},
            {"name": "Neighborhood Evening Culture Walk", "category": "Nightlife", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 1.5, "best_slot": "Evening", "description": "Browse softly lit squares, bookshops, and acoustic street performances."},
        ],
        "dining": [
            {"name": "Corner Morning Roastery & Bakery", "cuisine": "Local Cafe", "meal_type": "Breakfast", "price_tier": "$", "estimated_cost_per_person_usd": 9, "signature_dish": "Fresh regional pastry & house coffee", "dietary_note": food_pref},
            {"name": "Central Market Kitchen Counter", "cuisine": "Regional Home-Style", "meal_type": "Lunch", "price_tier": "$", "estimated_cost_per_person_usd": 14, "signature_dish": "Daily seasonal market plate", "dietary_note": food_pref},
            {"name": "Neighborhood Courtyard Bistro", "cuisine": "Contemporary Local", "meal_type": "Dinner", "price_tier": "$$", "estimated_cost_per_person_usd": 26, "signature_dish": "Farm-to-table tasting platter", "dietary_note": food_pref},
            {"name": "Old Quarter Tea & Dessert House", "cuisine": "Cafe & Sweets", "meal_type": "Cafe", "price_tier": "$", "estimated_cost_per_person_usd": 8, "signature_dish": "Artisan sweet & herbal infusion", "dietary_note": food_pref},
        ],
        "dishes": ["Seasonal market stew / grain bowl", "Regional flatbread or noodle dish", "Local orchard pastry", "Signature coffee or herbal tea"],
        "transit": [
            "Prioritize municipal rail, metro, tram, or electric bus day passes.",
            "Group attractions by neighborhood to walk comfortably between stops.",
        ],
        "walkable_zones": ["Historic Core pedestrian streets", "Central Market to Park corridor", "Waterfront promenade"],
        "less_crowded": [
            "Visit flagship monuments before 09:00 and explore secondary neighborhoods midday.",
            "Trade tourist-row dining strips for side-street eateries two blocks off main squares.",
        ],
        "eco_tips": [
            "Carry a reusable water bottle and compact shopping tote.",
            "Choose locally owned guesthouses and transit-accessible stays.",
            "Support community markets and artisan cooperatives directly.",
        ],
        "pins": [
            (f"{destination} Historic Core", "Attraction", lat, lon, "Central walking hub"),
            ("Heritage Museum Quarter", "Attraction", lat + 0.011, lon + 0.012, "Cultural exhibitions"),
            ("Central Market", "Dining", lat - 0.008, lon + 0.009, "Local produce & casual eats"),
            ("Botanical Park Pavilion", "Hidden Gem", lat + 0.016, lon - 0.014, "Quiet green corridor"),
            ("Main Transit Hub", "Transit", lat - 0.012, lon - 0.007, "Public rail/bus interchange"),
        ],
    }


def generate_demo_travel_plan(
    req: TripRequest,
    progress_callback: ProgressCallback | None = None,
    fallback_reason: str | None = None,
) -> TravelPlanResult:
    """Generate a rich, structurally valid TravelPlanResult in offline Demo Mode."""
    trace: list[AgentTraceEvent] = []

    def _record(agent_name: str, stage: str, summary: str, sleep_s: float = 0.06) -> None:
        if progress_callback:
            progress_callback(agent_name, "running", f"Running {agent_name}...")
        t0 = time.perf_counter()
        if sleep_s > 0:
            time.sleep(sleep_s)
        dur = int((time.perf_counter() - t0) * 1000)
        trace.append(
            AgentTraceEvent(
                agent_name=agent_name,
                stage=stage,
                status="completed",
                summary=f"[Demo Mode] {summary}",
                duration_ms=max(12, dur),
            )
        )
        if progress_callback:
            progress_callback(agent_name, "completed", summary)

    per_person_per_day = round(req.total_budget_usd / (req.travelers * req.duration_days), 2)
    tier = _classify_budget_tier(per_person_per_day)
    pace = "Relaxed" if req.travel_style in {"Eco & Slow Travel", "Luxury Escape"} else (
        "Active" if req.travel_style in {"Adventure & Outdoors", "Budget Backpacker"} else "Moderate"
    )

    # 1. Traveler Profile Agent
    profile = TravelerProfile(
        origin=req.origin,
        destination=req.destination,
        trip_duration_days=req.duration_days,
        travelers=req.travelers,
        total_budget_usd=req.total_budget_usd,
        budget_per_person_per_day=per_person_per_day,
        budget_tier=tier,
        travel_style=req.travel_style,
        priority_interests=req.interests,
        food_preferences=req.food_preferences,
        accommodation_pref=req.accommodation_pref,
        key_constraints=[
            f"Budget ceiling: ${req.total_budget_usd:,.0f} USD total",
            f"Dietary focus: {req.food_preferences}",
            f"Accommodation style: {req.accommodation_pref}",
        ],
        recommended_pace=pace,
    )
    _record(
        "TravelerProfileAgent",
        "Profiling",
        f"Structured profile: {req.duration_days}d · {req.travelers} pax · {tier} tier (~${per_person_per_day:,.0f}/person/day).",
    )

    # 2. Parallel Research (Destination + Activities/Food + Sustainability)
    raw_profile = find_curated_profile(req.destination) or _build_generic_profile(
        req.destination, req.interests, req.food_preferences
    )
    dest_display = raw_profile["display"]

    dest_research = DestinationResearch(
        destination_summary=raw_profile["summary"],
        season_and_weather_note=raw_profile["season_note"],
        highlights=raw_profile["highlights"],
        hidden_gems=[HiddenGem(**g) for g in raw_profile["hidden_gems"]],
        neighborhoods=raw_profile["neighborhoods"],
        practical_advisories=raw_profile["advisories"],
        data_disclaimer=(
            "DEMO MODE: Curated offline destination sample. Verify live hours, advisories, "
            "and entry rules before booking."
        ),
    )
    _record(
        "DestinationResearchAgent",
        "Parallel Research",
        f"Mapped {len(dest_research.highlights)} highlights and {len(dest_research.hidden_gems)} hidden gems for {dest_display}.",
    )

    activities_food = ActivitiesAndFood(
        activities=[ActivityRecommendation(**a) for a in raw_profile["activities"]],
        dining=[DiningRecommendation(**d) for d in raw_profile["dining"]],
        must_try_dishes=raw_profile["dishes"],
    )
    _record(
        "ActivitiesAndFoodAgent",
        "Parallel Research",
        f"Curated {len(activities_food.activities)} activities & {len(activities_food.dining)} dining picks ({req.food_preferences}).",
    )

    eco_score = 86 if "Eco" in req.travel_style else (82 if find_curated_profile(req.destination) else 77)
    sustainability = SustainabilityPlan(
        eco_score=eco_score,
        carbon_saving_note=(
            f"Favoring public transit, clustered walking days, and locally run stays in {dest_display} "
            "meaningfully lowers local transport emissions versus daily private car transfers."
        ),
        transit_recommendations=raw_profile["transit"],
        walkable_zones=raw_profile["walkable_zones"],
        less_crowded_alternatives=raw_profile["less_crowded"],
        responsible_travel_tips=raw_profile["eco_tips"],
    )
    _record(
        "SustainabilityAgent",
        "Parallel Research",
        f"Scored eco feasibility {eco_score}/100 with {len(sustainability.transit_recommendations)} low-carbon transit options.",
    )

    # 3. Budget Optimization Agent
    budget = build_budget_breakdown(
        origin=req.origin,
        destination=dest_display,
        duration_days=req.duration_days,
        travelers=req.travelers,
        total_budget_usd=req.total_budget_usd,
        travel_style=req.travel_style,
        accommodation_pref=req.accommodation_pref,
    )
    _record(
        "BudgetOptimizationAgent",
        "Budgeting",
        f"Estimated total ${budget.total_estimated_usd:,.0f} vs ${budget.user_budget_usd:,.0f} ceiling ({budget.utilization_pct:.1f}%).",
    )

    # 4. Final Itinerary Agent
    acts = activities_food.activities
    dining = activities_food.dining
    neighborhoods = dest_research.neighborhoods or [dest_display]
    days: list[DayPlan] = []
    themes = [
        "Arrival, Old Quarters & Local Flavors",
        "Heritage Icons & Hidden Corners",
        "Artisan Crafts, Markets & Neighborhood Walks",
        "Green Escapes & Slow Exploration",
        "Coastal / Ridge Views & Cultural Finale",
        "Slow Morning & Sustainable Farewell",
    ]

    morning_pool = [a for a in acts if a.best_slot.lower() == "morning"] or acts
    afternoon_pool = [a for a in acts if a.best_slot.lower() == "afternoon"] or acts
    evening_pool = [a for a in acts if a.best_slot.lower() == "evening"] or acts

    target_daily_spend = round(
        sum(c.estimated_usd for c in budget.categories if c.category in {"Food & Dining", "Activities & Entry", "Local Transit"})
        / max(1, req.duration_days),
        2,
    )

    for idx in range(req.duration_days):
        day_date = (req.start_date + timedelta(days=idx)).isoformat()
        hood = neighborhoods[idx % len(neighborhoods)]
        m_act = morning_pool[idx % len(morning_pool)]
        a_act = afternoon_pool[idx % len(afternoon_pool)]
        e_act = evening_pool[idx % len(evening_pool)]

        b_dining = dining[idx % len(dining)]
        l_dining = dining[(idx + 1) % len(dining)]
        d_dining = dining[(idx + 2) % len(dining)]

        transit_line = sustainability.transit_recommendations[idx % len(sustainability.transit_recommendations)]
        eco_line = sustainability.responsible_travel_tips[idx % len(sustainability.responsible_travel_tips)]

        m_cost = round(m_act.estimated_cost_per_person_usd * req.travelers + b_dining.estimated_cost_per_person_usd * req.travelers, 2)
        a_cost = round(a_act.estimated_cost_per_person_usd * req.travelers + l_dining.estimated_cost_per_person_usd * req.travelers, 2)
        e_cost = round(e_act.estimated_cost_per_person_usd * req.travelers + d_dining.estimated_cost_per_person_usd * req.travelers, 2)

        blocks = [
            TimeBlock(
                slot="Morning",
                time_range="08:30 – 12:00",
                title=m_act.name,
                description=m_act.description,
                location=hood,
                transit_tip=transit_line,
                estimated_cost_usd=m_cost,
                dining_suggestion=f"{b_dining.name} — {b_dining.signature_dish} ({b_dining.price_tier})",
                eco_tip="Start early to enjoy cooler air and lighter crowds.",
            ),
            TimeBlock(
                slot="Afternoon",
                time_range="13:00 – 17:00",
                title=a_act.name,
                description=a_act.description,
                location=f"{hood} & nearby district",
                transit_tip="Clustered walking route; public bus/metro optional for longer hops.",
                estimated_cost_usd=a_cost,
                dining_suggestion=f"{l_dining.name} — {l_dining.signature_dish} ({l_dining.price_tier})",
                eco_tip=eco_line,
            ),
            TimeBlock(
                slot="Evening",
                time_range="18:30 – 21:15",
                title=e_act.name,
                description=e_act.description,
                location=f"{hood} / Central Promenade",
                transit_tip="Easy stroll or short evening transit ride back to your stay.",
                estimated_cost_usd=e_cost,
                dining_suggestion=f"{d_dining.name} — {d_dining.signature_dish} ({d_dining.price_tier})",
                eco_tip="Support independent neighborhood eateries serving seasonal ingredients.",
            ),
        ]
        walk_km = round(4.8 + (idx % 3) * 1.1, 1)
        days.append(
            DayPlan(
                day_number=idx + 1,
                date_str=day_date,
                theme=themes[idx % len(themes)],
                neighborhood_focus=hood,
                blocks=blocks,
                daily_estimated_cost_usd=round(max(m_cost + a_cost + e_cost, target_daily_spend * 0.7), 2),
                walking_distance_km=walk_km,
            )
        )

    _record(
        "FinalItineraryAgent",
        "Synthesis",
        f"Assembled {len(days)}-day schedule ({len(days) * 3} clustered Morning/Afternoon/Evening blocks).",
    )

    # 5. Itinerary Reviewer Agent
    issues: list[ReviewIssue] = []
    if not budget.within_budget:
        issues.append(
            ReviewIssue(
                severity="Warning",
                category="Budget",
                description=f"Optimized estimate (${budget.total_estimated_usd:,.0f}) still sits above target (${budget.user_budget_usd:,.0f}).",
                recommendation="Shorten trip by 1 day, pick hostel/guesthouse stays, or prioritize free walking experiences.",
            )
        )
    else:
        issues.append(
            ReviewIssue(
                severity="Info",
                category="Budget",
                description=f"Estimated plan utilizes {budget.utilization_pct:.1f}% of your target budget with healthy flex headroom.",
                recommendation="Keep a 6–8% contingency buffer for spontaneous local experiences.",
            )
        )

    issues.append(
        ReviewIssue(
            severity="Info",
            category="Pacing",
            description="Daily walking averages 4.8–7.0 km across clustered neighborhoods with no overlapping slots.",
            recommendation="Pack comfortable shoes and swap one afternoon walk for a transit hop on warmer days.",
        )
    )
    if fallback_reason:
        issues.append(
            ReviewIssue(
                severity="Info",
                category="Schedule",
                description=f"Generated via clearly labeled offline Demo Mode ({fallback_reason}).",
                recommendation="Add GOOGLE_API_KEY in .env or the sidebar to enable live Google ADK + Gemini grounding.",
            )
        )

    review = ReviewReport(
        overall_score=90 if budget.within_budget else 81,
        budget_consistent=budget.within_budget,
        schedule_conflicts_found=0,
        distance_feasible=True,
        summary=(
            f"Balanced {req.duration_days}-day {dest_display} itinerary with zero scheduling conflicts, "
            f"realistic neighborhood clustering, and a {eco_score}/100 sustainability score."
        ),
        issues=issues,
        applied_improvements=[
            "Grouped same-day activities within adjacent wards to prevent backtracking.",
            "Balanced paid cultural highlights with free viewpoints, markets, and riverside walks.",
            f"Aligned dining slots with '{req.food_preferences}' preferences across all days.",
        ],
    )
    _record(
        "ItineraryReviewerAgent",
        "Quality Review",
        f"Completed audit: QA score {review.overall_score}/100 · 0 schedule conflicts · distance feasible.",
    )
    total_ms = sum(ev.duration_ms for ev in trace)
    trace.insert(
        0,
        AgentTraceEvent(
            agent_name="TravelCoordinator",
            stage="Orchestration",
            status="completed",
            summary=f"[Demo Mode] Orchestrated 7 specialist stages ({total_ms / 1000:.2f}s).",
            duration_ms=total_ms,
        ),
    )

    # Map locations
    map_pins = [
        MapLocation(
            name=pin[0],
            category=pin[1],
            day=(idx % req.duration_days) + 1,
            lat=pin[2],
            lon=pin[3],
            description=pin[4],
        )
        for idx, pin in enumerate(raw_profile.get("pins", []))
    ]

    travel_tips = list(dest_research.practical_advisories) + [
        "Download offline maps and transit routes before heading out each morning.",
        "Confirm opening days of museums and markets — many close one weekday.",
        "All prices shown are approximate planning estimates, not confirmed live booking quotes.",
    ]
    packing = [
        "Comfortable broken-in walking shoes",
        "Reusable filtered water bottle & compact tote",
        "Universal travel adapter & offline transit app",
        "Light breathable layers & compact rain layer",
        "Small daypack for markets and day excursions",
    ]

    note_prefix = (
        f"Demo Mode sample itinerary ({fallback_reason}). " if fallback_reason else "Demo Mode sample itinerary. "
    )

    return TravelPlanResult(
        plan_id=f"rw-{uuid.uuid4().hex[:10]}",
        created_at=datetime.now().isoformat(timespec="seconds"),
        mode="demo_fallback",
        model_used="demo-offline-engine",
        request=req,
        title=f"{req.duration_days}-Day {req.travel_style} Journey to {dest_display}",
        tagline=f"Budget-conscious, low-carbon itinerary from {req.origin} ({tier} tier)",
        overview=note_prefix + dest_research.destination_summary,
        traveler_profile=profile,
        destination_research=dest_research,
        activities_food=activities_food,
        sustainability_plan=sustainability,
        budget_breakdown=budget,
        days=days,
        review_report=review,
        map_locations=map_pins,
        travel_tips=travel_tips,
        packing_highlights=packing,
        agent_trace=trace,
        raw_agent_outputs={
            "traveler_profile": profile.model_dump_json(indent=2),
            "destination_research": dest_research.model_dump_json(indent=2),
            "activities_food": activities_food.model_dump_json(indent=2),
            "sustainability_plan": sustainability.model_dump_json(indent=2),
            "budget_analysis": budget.model_dump_json(indent=2),
            "review_report": review.model_dump_json(indent=2),
        },
    )
