"""Tests for Google ADK agent hierarchy, orchestration wiring, JSON parser, and Demo fallback."""

import asyncio
from datetime import date, timedelta

from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent

from agents import AGENT_ARCHITECTURE_META, create_travel_coordinator
from utils.config import AppConfig
from utils.schemas import TripRequest
from workflows.travel_workflow import extract_json_object, run_travel_planning_pipeline


def test_adk_coordinator_hierarchy_and_unique_output_keys():
    coordinator = create_travel_coordinator(model="gemini-2.5-flash", use_google_search=True)
    assert isinstance(coordinator, SequentialAgent)
    assert coordinator.name == "TravelCoordinator"
    assert len(coordinator.sub_agents) == 5

    # Exact stage sequence
    stage_names = [a.name for a in coordinator.sub_agents]
    assert stage_names == [
        "TravelerProfileAgent",
        "ParallelResearchTeam",
        "BudgetOptimizationAgent",
        "FinalItineraryAgent",
        "ItineraryReviewerAgent",
    ]

    # Parallel research branch
    parallel = coordinator.sub_agents[1]
    assert isinstance(parallel, ParallelAgent)
    assert len(parallel.sub_agents) == 3
    parallel_keys = [a.output_key for a in parallel.sub_agents]
    assert len(set(parallel_keys)) == 3  # zero key collision

    # Collect all LlmAgents and verify unique output keys + tools wired
    all_llm_agents: list[LlmAgent] = []
    for sub in coordinator.sub_agents:
        if isinstance(sub, ParallelAgent):
            all_llm_agents.extend(sub.sub_agents)
        elif isinstance(sub, LlmAgent):
            all_llm_agents.append(sub)

    assert len(all_llm_agents) == 7
    all_keys = [a.output_key for a in all_llm_agents]
    assert len(set(all_keys)) == 7

    # Destination has google_search; Budget has 2 FunctionTools
    dest_agent = next(a for a in all_llm_agents if a.name == "DestinationResearchAgent")
    budget_agent = next(a for a in all_llm_agents if a.name == "BudgetOptimizationAgent")
    assert len(dest_agent.tools) == 1
    assert len(budget_agent.tools) == 2

    # Architecture metadata aligns with all 8 named components
    assert len(AGENT_ARCHITECTURE_META) == 8


def test_extract_json_object_variants():
    assert extract_json_object('{"a": 1}') == {"a": 1}
    assert extract_json_object('Sure!\n```json\n{"b": "ok"}\n```') == {"b": "ok"}
    assert extract_json_object('Result prefix {"c": [1, 2]} trailing') == {"c": [1, 2]}
    assert extract_json_object("no json here") == {}
    assert extract_json_object(None) == {}


def test_missing_api_key_uses_labeled_demo_fallback(tmp_path):
    cfg = AppConfig(
        google_api_key="",
        use_vertex_ai=False,
        model_name="gemini-2.5-flash",
        db_path=tmp_path / "db.sqlite",
        exports_dir=tmp_path / "exports",
    )
    assert cfg.is_demo_mode is True

    start = date.today() + timedelta(days=15)
    req = TripRequest(
        origin="Delhi, India",
        destination="Oaxaca, Mexico",
        start_date=start,
        end_date=start + timedelta(days=2),
        travelers=2,
        total_budget_usd=1600,
        travel_style="Culinary Focus",
        interests=["Local Food", "Culture"],
        food_preferences="No Restrictions",
        accommodation_pref="Mid-Range Hotel",
    )

    events = []
    plan = asyncio.run(
        run_travel_planning_pipeline(
            req=req,
            config=cfg,
            force_demo=False,
            progress_callback=lambda name, state, msg: events.append((name, state)),
        )
    )
    assert plan.mode == "demo_fallback"
    assert plan.model_used == "demo-offline-engine"
    assert len(plan.days) == 3
    assert len(plan.agent_trace) >= 7
    assert any(st == "completed" for _, st in events)
    assert len(plan.map_locations) >= 1
