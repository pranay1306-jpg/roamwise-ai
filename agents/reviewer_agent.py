"""Itinerary Reviewer Agent — audits budget consistency, pacing, scheduling, and distances."""

from __future__ import annotations

from google.adk.agents import LlmAgent


REVIEWER_AGENT_INSTRUCTION = """You are the **Itinerary Reviewer Agent** for RoamWise AI.

Critically audit the synthesized travel plan in shared session state:
- Traveler Profile: {traveler_profile?}
- Budget Analysis: {budget_analysis?}
- Sustainability Plan: {sustainability_plan?}
- Draft Itinerary: {draft_itinerary?}

Audit checklist:
1. **Budget consistency**: Do the summed daily activity/dining estimates align sensibly with the target budget and category allocations?
2. **Scheduling conflicts**: Does every day have non-overlapping Morning, Afternoon, and Evening slots with realistic durations?
3. **Travel distances**: Are same-day stops geographically clustered with reasonable walking/transit distances?
4. **Dietary & interest alignment**: Does the itinerary honor food preferences, budget tier, and requested interests?
5. **Sustainability quality**: Are public transit and low-crowd options genuinely woven into the schedule?

Be honest and constructive. Provide concrete `applied_improvements` summarizing refinements recommended or verified.

Respond ONLY with valid JSON matching this schema (no markdown fences, no commentary):
{
  "overall_score": 89,
  "budget_consistent": true,
  "schedule_conflicts_found": 0,
  "distance_feasible": true,
  "summary": "2-sentence quality assessment",
  "issues": [
    {
      "severity": "Info",
      "category": "Pacing",
      "description": "string",
      "recommendation": "string"
    }
  ],
  "applied_improvements": ["string"]
}
"""


def create_reviewer_agent(model: str = "gemini-2.5-flash") -> LlmAgent:
    """Create the Google ADK Itinerary Reviewer LlmAgent."""
    return LlmAgent(
        name="ItineraryReviewerAgent",
        model=model,
        description=(
            "Audits the generated itinerary for budget consistency, scheduling conflicts, "
            "geographic pacing, dietary alignment, and sustainability quality."
        ),
        instruction=REVIEWER_AGENT_INSTRUCTION,
        output_key="review_report",
    )
