"""Pydantic v2 structured schemas shared across RoamWise AI agents, storage, and UI."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


TravelStyle = Literal[
    "Balanced",
    "Budget Backpacker",
    "Cultural Immersion",
    "Eco & Slow Travel",
    "Comfort Explorer",
    "Luxury Escape",
    "Adventure & Outdoors",
    "Culinary Focus",
]

AccommodationType = Literal[
    "Hostel / Guesthouse",
    "Boutique Eco-Lodge",
    "Budget Hotel",
    "Mid-Range Hotel",
    "Serviced Apartment",
    "Resort / Luxury Stay",
]

FoodPreference = Literal[
    "No Restrictions",
    "Vegetarian",
    "Vegan",
    "Jain",
    "Non-Vegetarian",
    "Halal",
    "Gluten-Free",
    "Pescatarian",
    "Local Street Food Lover",
]


class TripRequest(BaseModel):
    """User-submitted travel planning request."""

    origin: str = Field(..., min_length=2, max_length=120)
    destination: str = Field(..., min_length=2, max_length=120)
    start_date: date
    end_date: date
    travelers: int = Field(..., ge=1, le=20)
    total_budget_usd: float = Field(..., ge=100, le=200000)
    travel_style: str = Field(default="Balanced")
    interests: list[str] = Field(default_factory=lambda: ["Culture", "Local Food", "Nature"])
    food_preferences: str = Field(default="No Restrictions")
    accommodation_pref: str = Field(default="Mid-Range Hotel")
    special_notes: str = Field(default="", max_length=600)

    @field_validator("origin", "destination")
    @classmethod
    def strip_text(cls, v: str) -> str:
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 2:
            raise ValueError("Location must be at least 2 characters long.")
        return cleaned

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days + 1

    @property
    def nights(self) -> int:
        return max(1, self.duration_days - 1)


class TravelerProfile(BaseModel):
    """Structured output of the Traveler Profile Agent."""

    origin: str
    destination: str
    trip_duration_days: int = Field(..., ge=1)
    travelers: int = Field(..., ge=1)
    total_budget_usd: float = Field(..., gt=0)
    budget_per_person_per_day: float = Field(..., gt=0)
    budget_tier: str
    travel_style: str
    priority_interests: list[str] = Field(default_factory=list)
    food_preferences: str
    accommodation_pref: str
    key_constraints: list[str] = Field(default_factory=list)
    recommended_pace: str = "Moderate"


class HiddenGem(BaseModel):
    """Lesser-known attraction or neighborhood."""

    name: str
    why_visit: str
    best_time: str
    crowd_level: str = "Low"


class MapLocation(BaseModel):
    """Geographic pin used by the interactive Folium map."""

    name: str
    category: str = "Attraction"  # Attraction | Dining | Stay | Transit | Hidden Gem
    day: int | None = None
    lat: float
    lon: float
    description: str = ""
    estimated_cost_usd: float = 0.0


class DestinationResearch(BaseModel):
    """Structured output of the Destination Research Agent."""

    destination_summary: str
    season_and_weather_note: str
    highlights: list[str] = Field(default_factory=list)
    hidden_gems: list[HiddenGem] = Field(default_factory=list)
    neighborhoods: list[str] = Field(default_factory=list)
    practical_advisories: list[str] = Field(default_factory=list)
    data_disclaimer: str = (
        "Information reflects general destination knowledge and search summaries; "
        "verify seasonal hours, advisories, and visa rules before departure."
    )


class DiningRecommendation(BaseModel):
    """Restaurant or local food recommendation."""

    name: str
    cuisine: str
    meal_type: str  # Breakfast | Lunch | Dinner | Cafe | Street Food
    price_tier: str  # $ | $$ | $$$
    estimated_cost_per_person_usd: float
    signature_dish: str
    dietary_note: str = ""


class ActivityRecommendation(BaseModel):
    """Activity or attraction recommendation categorized by cost."""

    name: str
    category: str
    cost_tier: str  # Free | Low | Moderate | Premium
    estimated_cost_per_person_usd: float
    duration_hours: float
    best_slot: str  # Morning | Afternoon | Evening
    description: str


class ActivitiesAndFood(BaseModel):
    """Structured output of the Activities and Food Agent."""

    activities: list[ActivityRecommendation] = Field(default_factory=list)
    dining: list[DiningRecommendation] = Field(default_factory=list)
    must_try_dishes: list[str] = Field(default_factory=list)


class SustainabilityPlan(BaseModel):
    """Structured output of the Sustainability Agent."""

    eco_score: int = Field(default=78, ge=1, le=100)
    carbon_saving_note: str
    transit_recommendations: list[str] = Field(default_factory=list)
    walkable_zones: list[str] = Field(default_factory=list)
    less_crowded_alternatives: list[str] = Field(default_factory=list)
    responsible_travel_tips: list[str] = Field(default_factory=list)


class BudgetCategory(BaseModel):
    """Single expense category in the budget breakdown."""

    category: str  # Transportation | Accommodation | Food & Dining | Activities & Entry | Local Transit | Buffer / Misc
    estimated_usd: float = Field(..., ge=0)
    share_pct: float = Field(..., ge=0, le=100)
    per_person_usd: float = Field(..., ge=0)
    notes: str = ""


class BudgetBreakdown(BaseModel):
    """Structured output of the Budget Optimization Agent."""

    user_budget_usd: float
    total_estimated_usd: float
    remaining_or_over_usd: float
    within_budget: bool
    utilization_pct: float
    categories: list[BudgetCategory] = Field(default_factory=list)
    daily_estimated_usd: float
    per_person_total_usd: float
    saving_suggestions: list[str] = Field(default_factory=list)
    disclaimer: str = (
        "All costs are planning estimates only — not confirmed quotes, live fares, "
        "or guaranteed hotel/booking availability."
    )


class TimeBlock(BaseModel):
    """Single scheduled block inside a day plan."""

    slot: str  # Morning | Afternoon | Evening
    time_range: str
    title: str
    description: str
    location: str
    transit_tip: str
    estimated_cost_usd: float = Field(default=0.0, ge=0)
    dining_suggestion: str = ""
    eco_tip: str = ""


class DayPlan(BaseModel):
    """Full plan for a single day of the trip."""

    day_number: int = Field(..., ge=1)
    date_str: str
    theme: str
    neighborhood_focus: str
    blocks: list[TimeBlock] = Field(default_factory=list)
    daily_estimated_cost_usd: float = Field(default=0.0, ge=0)
    walking_distance_km: float = Field(default=4.5, ge=0)


class ReviewIssue(BaseModel):
    """Single finding from the Itinerary Reviewer Agent."""

    severity: str  # Info | Warning | Critical
    category: str  # Budget | Pacing | Distance | Sustainability | Schedule
    description: str
    recommendation: str


class ReviewReport(BaseModel):
    """Structured output of the Itinerary Reviewer Agent."""

    overall_score: int = Field(default=88, ge=1, le=100)
    budget_consistent: bool = True
    schedule_conflicts_found: int = 0
    distance_feasible: bool = True
    summary: str
    issues: list[ReviewIssue] = Field(default_factory=list)
    applied_improvements: list[str] = Field(default_factory=list)


class AgentTraceEvent(BaseModel):
    """Observable execution trace step for the AI Planning Process page."""

    agent_name: str
    stage: str
    status: str  # completed | running | pending | warning
    summary: str
    duration_ms: int = 0
    timestamp: str = Field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))


class TravelPlanResult(BaseModel):
    """Complete synthesized output stored in SQLite and rendered in Streamlit."""

    plan_id: str
    created_at: str
    mode: str  # "live_adk" | "demo_fallback"
    model_used: str
    request: TripRequest
    title: str
    tagline: str
    overview: str
    traveler_profile: TravelerProfile
    destination_research: DestinationResearch
    activities_food: ActivitiesAndFood
    sustainability_plan: SustainabilityPlan
    budget_breakdown: BudgetBreakdown
    days: list[DayPlan] = Field(default_factory=list)
    review_report: ReviewReport
    map_locations: list[MapLocation] = Field(default_factory=list)
    travel_tips: list[str] = Field(default_factory=list)
    packing_highlights: list[str] = Field(default_factory=list)
    agent_trace: list[AgentTraceEvent] = Field(default_factory=list)
    raw_agent_outputs: dict[str, str] = Field(default_factory=dict)
