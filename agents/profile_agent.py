"""Traveler Profile Agent — extracts structured traveler preferences into session state."""

from __future__ import annotations

from google.adk.agents import LlmAgent


PROFILE_AGENT_INSTRUCTION = """You are the **Traveler Profile Agent** for RoamWise AI.

Analyze the user's travel request below and extract a clean, structured traveler profile JSON object.
Request context: {user_request_json?}

Your responsibilities:
1. Capture origin, destination, exact trip duration (days), traveler count, and total budget (USD).
2. Calculate `budget_per_person_per_day` accurately (total_budget_usd / (travelers * trip_duration_days)).
3. Classify `budget_tier` as one of: "Ultra-Budget", "Value", "Mid-Range", "Comfort", or "Luxury".
4. Distill `priority_interests`, `food_preferences`, `accommodation_pref`, and `key_constraints`.
5. Recommend a realistic daily pace (`Relaxed`, `Moderate`, or `Active`).

Respond ONLY with valid JSON matching this schema (no markdown code fences, no commentary):
{
  "origin": "string",
  "destination": "string",
  "trip_duration_days": 5,
  "travelers": 2,
  "total_budget_usd": 2000.0,
  "budget_per_person_per_day": 200.0,
  "budget_tier": "Mid-Range",
  "travel_style": "Balanced",
  "priority_interests": ["Culture", "Local Food"],
  "food_preferences": "No Restrictions",
  "accommodation_pref": "Mid-Range Hotel",
  "key_constraints": ["Keep transit simple", "Avoid rushing"],
  "recommended_pace": "Moderate"
}
"""


def create_profile_agent(model: str = "gemini-2.5-flash") -> LlmAgent:
    """Create the Google ADK Traveler Profile LlmAgent."""
    return LlmAgent(
        name="TravelerProfileAgent",
        model=model,
        description=(
            "Extracts user preferences, budget constraints, travel style, and pacing "
            "into structured JSON stored in shared session state."
        ),
        instruction=PROFILE_AGENT_INSTRUCTION,
        output_key="traveler_profile",
    )
