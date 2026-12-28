"""Destination Research Agent — researches attractions, hidden gems, and seasonality."""

from __future__ import annotations

from google.adk.agents import LlmAgent
from google.adk.tools import google_search


DESTINATION_AGENT_INSTRUCTION = """You are the **Destination Research Agent** for RoamWise AI.

Research the destination using the traveler profile in shared session state:
{traveler_profile?}
Original request fallback: {user_request_json?}

Your responsibilities:
1. Summarize why this destination fits the traveler's style and interests.
2. Note seasonal weather, shoulder-season advantages, and crowd patterns for the travel dates.
3. Highlight 4–6 signature attractions and 2–3 genuinely lesser-known hidden gems.
4. Identify the best walkable or transit-friendly neighborhoods to stay/explore.
5. Add practical advisories (etiquette, safety, transit cards, hydration).
6. Never fabricate live flight availability, hotel inventory, or guaranteed ticket prices.

Respond ONLY with valid JSON matching this schema (no markdown code fences, no extra text):
{
  "destination_summary": "string",
  "season_and_weather_note": "string",
  "highlights": ["string"],
  "hidden_gems": [
    {
      "name": "string",
      "why_visit": "string",
      "best_time": "string",
      "crowd_level": "Low"
    }
  ],
  "neighborhoods": ["string"],
  "practical_advisories": ["string"],
  "map_pins": [
    {
      "name": "string",
      "category": "Attraction",
      "lat": 35.0116,
      "lon": 135.7681,
      "description": "string"
    }
  ],
  "data_disclaimer": "General planning guidance; verify hours, advisories, and entry rules before travel."
}
"""


def create_destination_agent(
    model: str = "gemini-2.5-flash",
    use_google_search: bool = True,
) -> LlmAgent:
    """Create the Google ADK Destination Research LlmAgent.

    Equips built-in ADK `google_search` grounding when enabled.
    """
    tools = [google_search] if use_google_search else []
    return LlmAgent(
        name="DestinationResearchAgent",
        model=model,
        description=(
            "Researches destination highlights, lesser-known gems, neighborhoods, "
            "seasonal suitability, and practical advisories."
        ),
        instruction=DESTINATION_AGENT_INSTRUCTION,
        tools=tools,
        output_key="destination_research",
    )
