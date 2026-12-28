"""Travel Coordinator Agent — root Google ADK Sequential + Parallel orchestrator."""

from __future__ import annotations

from google.adk.agents import ParallelAgent, SequentialAgent

from agents.activities_agent import create_activities_agent
from agents.budget_agent import create_budget_agent
from agents.destination_agent import create_destination_agent
from agents.itinerary_agent import create_itinerary_agent
from agents.profile_agent import create_profile_agent
from agents.reviewer_agent import create_reviewer_agent
from agents.sustainability_agent import create_sustainability_agent


# Metadata powering the AI Planning Process visualization & README architecture view
AGENT_ARCHITECTURE_META: list[dict[str, str]] = [
    {
        "agent_name": "TravelCoordinator",
        "label": "Travel Coordinator",
        "stage": "Orchestration",
        "output_key": "root_pipeline",
        "role": "Root SequentialAgent coordinating the full multi-agent pipeline and session state.",
        "icon": "🧭",
    },
    {
        "agent_name": "TravelerProfileAgent",
        "label": "Traveler Profile Agent",
        "stage": "Profiling",
        "output_key": "traveler_profile",
        "role": "Extracts preferences, budget tier, constraints, and ideal pace into structured JSON.",
        "icon": "👤",
    },
    {
        "agent_name": "DestinationResearchAgent",
        "label": "Destination Research Agent",
        "stage": "Parallel Research",
        "output_key": "destination_research",
        "role": "Researches highlights, hidden gems, seasonality, neighborhoods & map pins (Search grounding).",
        "icon": "🗺️",
    },
    {
        "agent_name": "ActivitiesAndFoodAgent",
        "label": "Activities & Food Agent",
        "stage": "Parallel Research",
        "output_key": "activities_food",
        "role": "Curates experiences, dietary-aware dining, local cuisines & cost tiers.",
        "icon": "🍽️",
    },
    {
        "agent_name": "SustainabilityAgent",
        "label": "Sustainability Agent",
        "stage": "Parallel Research",
        "output_key": "sustainability_plan",
        "role": "Evaluates eco score, public transit, walkable zones & low-crowd alternatives.",
        "icon": "🌿",
    },
    {
        "agent_name": "BudgetOptimizationAgent",
        "label": "Budget Optimization Agent",
        "stage": "Budgeting",
        "output_key": "budget_analysis",
        "role": "Calls deterministic FunctionTools to calculate category costs and optimization levers.",
        "icon": "💰",
    },
    {
        "agent_name": "FinalItineraryAgent",
        "label": "Final Itinerary Agent",
        "stage": "Synthesis",
        "output_key": "draft_itinerary",
        "role": "Combines all shared session outputs into a cohesive day-by-day itinerary.",
        "icon": "📅",
    },
    {
        "agent_name": "ItineraryReviewerAgent",
        "label": "Itinerary Reviewer Agent",
        "stage": "Quality Review",
        "output_key": "review_report",
        "role": "Audits budget consistency, scheduling conflicts, distances & sustainability.",
        "icon": "✅",
    },
]


def build_parallel_research_agent(
    model: str = "gemini-2.5-flash",
    use_google_search: bool = True,
) -> ParallelAgent:
    """Build the ADK ParallelAgent fanning out destination, activities/food, and sustainability."""
    return ParallelAgent(
        name="ParallelResearchTeam",
        description=(
            "Runs DestinationResearchAgent, ActivitiesAndFoodAgent, and SustainabilityAgent "
            "concurrently with isolated output_key slots in shared session state."
        ),
        sub_agents=[
            create_destination_agent(model=model, use_google_search=use_google_search),
            create_activities_agent(model=model),
            create_sustainability_agent(model=model),
        ],
    )


def create_travel_coordinator(
    model: str = "gemini-2.5-flash",
    use_google_search: bool = True,
) -> SequentialAgent:
    """Build the root RoamWise AI Travel Coordinator SequentialAgent.

    Exact orchestration topology:
      TravelCoordinator (SequentialAgent)
        ├── TravelerProfileAgent (LlmAgent -> output_key='traveler_profile')
        ├── ParallelResearchTeam (ParallelAgent)
        │     ├── DestinationResearchAgent (LlmAgent + google_search -> 'destination_research')
        │     ├── ActivitiesAndFoodAgent (LlmAgent -> 'activities_food')
        │     └── SustainabilityAgent (LlmAgent -> 'sustainability_plan')
        ├── BudgetOptimizationAgent (LlmAgent + FunctionTools -> 'budget_analysis')
        ├── FinalItineraryAgent (LlmAgent -> 'draft_itinerary')
        └── ItineraryReviewerAgent (LlmAgent -> 'review_report')
    """
    profile_agent = create_profile_agent(model=model)
    parallel_research = build_parallel_research_agent(
        model=model,
        use_google_search=use_google_search,
    )
    budget_agent = create_budget_agent(model=model)
    itinerary_agent = create_itinerary_agent(model=model)
    reviewer_agent = create_reviewer_agent(model=model)

    return SequentialAgent(
        name="TravelCoordinator",
        description=(
            "Root RoamWise AI travel planning orchestrator combining sequential and parallel "
            "Google ADK agents through shared session state."
        ),
        sub_agents=[
            profile_agent,
            parallel_research,
            budget_agent,
            itinerary_agent,
            reviewer_agent,
        ],
    )
