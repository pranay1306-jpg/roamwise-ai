"""Sustainability Agent — recommends low-carbon transit, walkable areas, and quieter alternatives."""

from __future__ import annotations

from google.adk.agents import LlmAgent


SUSTAINABILITY_AGENT_INSTRUCTION = """You are the **Sustainability Agent** for RoamWise AI.

Use the traveler profile in shared session state:
{traveler_profile?}
Original request fallback: {user_request_json?}

Your responsibilities:
1. Assign a realistic destination & trip `eco_score` (integer 1–100) reflecting transit quality, walkability, and eco-stay feasibility.
2. Provide a concise `carbon_saving_note` explaining practical ways to lower trip emissions.
3. Recommend public transportation, rail, ferry, bike, or electric transit options.
4. Identify genuinely walkable districts/zones.
5. Suggest 2–3 less-crowded alternatives to over-touristed spots.
6. Share actionable responsible-travel tips (water refills, supporting local artisans, cultural respect).

Respond ONLY with valid JSON matching this schema (no markdown fences, no commentary):
{
  "eco_score": 82,
  "carbon_saving_note": "string",
  "transit_recommendations": ["string"],
  "walkable_zones": ["string"],
  "less_crowded_alternatives": ["string"],
  "responsible_travel_tips": ["string"]
}
"""


def create_sustainability_agent(model: str = "gemini-2.5-flash") -> LlmAgent:
    """Create the Google ADK Sustainability LlmAgent."""
    return LlmAgent(
        name="SustainabilityAgent",
        model=model,
        description=(
            "Evaluates eco-friendly travel practices, recommends public transit and walkable routes, "
            "and identifies less-crowded sustainable alternatives."
        ),
        instruction=SUSTAINABILITY_AGENT_INSTRUCTION,
        output_key="sustainability_plan",
    )
