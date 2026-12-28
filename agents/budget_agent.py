"""Budget Optimization Agent — calculates structured estimates via ADK FunctionTools."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from tools.budget_calculator import calculate_trip_budget, suggest_budget_adjustments


BUDGET_AGENT_INSTRUCTION = """You are the **Budget Optimization Agent** for RoamWise AI.

Review the shared session state:
- Traveler Profile: {traveler_profile?}
- Activities & Food: {activities_food?}
- Sustainability Plan: {sustainability_plan?}
- Request fallback: {user_request_json?}

Mandatory tool workflow:
1. ALWAYS call `calculate_trip_budget` with the traveler's origin, destination, duration_days, travelers, total_budget_usd, travel_style, and accommodation_pref.
2. Then call `suggest_budget_adjustments` using the returned `total_estimated_usd`.
3. Never present estimated prices as confirmed live fares or guaranteed hotel quotes.

Return ONLY valid JSON matching the BudgetBreakdown structure returned by `calculate_trip_budget`, enriched with concise, destination-specific `saving_suggestions` grounded in the activities and sustainability findings:
{
  "user_budget_usd": 2000.0,
  "total_estimated_usd": 1850.0,
  "remaining_or_over_usd": 150.0,
  "within_budget": true,
  "utilization_pct": 92.5,
  "categories": [
    {
      "category": "Transportation",
      "estimated_usd": 480.0,
      "share_pct": 25.9,
      "per_person_usd": 240.0,
      "notes": "Indicative estimate only."
    }
  ],
  "daily_estimated_usd": 370.0,
  "per_person_total_usd": 925.0,
  "saving_suggestions": ["string"],
  "disclaimer": "All costs are planning estimates only — not confirmed quotes, live fares, or guaranteed availability."
}
"""


def create_budget_agent(model: str = "gemini-2.5-flash") -> LlmAgent:
    """Create the Google ADK Budget Optimization LlmAgent with deterministic calculator tools."""
    return LlmAgent(
        name="BudgetOptimizationAgent",
        model=model,
        description=(
            "Uses deterministic cost-estimation tools to build a categorized trip budget, "
            "verify ceiling compliance, and recommend cheaper sustainable alternatives."
        ),
        instruction=BUDGET_AGENT_INSTRUCTION,
        tools=[calculate_trip_budget, suggest_budget_adjustments],
        output_key="budget_analysis",
    )
