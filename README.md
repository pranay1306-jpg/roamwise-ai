# RoamWise AI

> **Multi-Agent Sustainable & Budget-Conscious Travel Planner** powered by **Google Agent Development Kit (Google ADK)**, **Gemini**, **Streamlit**, **Plotly**, and **Folium**.

RoamWise AI orchestrates **8 specialized AI agents** using genuine Google ADK workflow primitives (`SequentialAgent` + `ParallelAgent` + shared session state + `FunctionTool`s + optional `google_search` grounding) to transform raw travel preferences into a personalized, geographically clustered, budget-verified, and eco-conscious itinerary — complete with interactive analytics, route mapping, SQLite persistence, and downloadable PDF travel briefs.

---

## Problem Statement

Most travel planners either dump generic LLM lists with zero budget accountability or require travelers to manually juggle research blogs, maps, spreadsheets, and sustainability tips. **RoamWise AI** solves this by decomposing trip planning into specialized collaborative agents sharing structured state, combining deterministic financial math with qualitative destination curation and automated itinerary quality review.

---

## Key Features

- **Real Google ADK Multi-Agent Orchestration** — `SequentialAgent` root coordinator wrapping a concurrent `ParallelAgent` research fan-out (`output_key` isolation prevents collisions or race conditions).
- **Deterministic Budget Optimization** — Real ADK `FunctionTool`s calculate category-level USD estimates (Transportation, Accommodation, Food, Activities, Local Transit, Buffer) and suggest realistic cost-saving levers without fabricating live fares.
- **Sustainability & Crowd Intelligence** — Eco scoring, public transit routing, walkable zones, and lesser-known alternatives to over-touristed corridors.
- **Interactive Streamlit SaaS Dashboard** — Editorial dark-navy & soft-cream interface with 6 pages:
  1. **Home / Dashboard** — Hero overview, platform metrics, featured sustainable destinations, and recent trips.
  2. **Plan a Trip** — Complete preference form with budget slider, date/traveler validation, and live execution board.
  3. **AI Planning Process** — Visual orchestration graph, per-agent latency trace, and shared session state JSON inspector.
  4. **Generated Itinerary** — Day-by-day Morning/Afternoon/Evening blocks, interactive Folium map, dining & hidden gems, sustainability breakdown, QA audit, and packing tips.
  5. **Budget Dashboard** — Interactive Plotly donut, gauge, category comparison, and daily spend charts.
  6. **Saved Trips** — Searchable SQLite trip library with one-click reload, PDF export, and delete.
- **India-Ready Currency & Regional Defaults** — Defaults to **INR (`₹`)** with Indian number formatting (`₹1,000`, `₹25,000`, `₹1,50,000`, `₹12,50,000`), lakh/crore hints, **DD-MM-YYYY** dates, `en-IN` / `Asia/Kolkata`, metric units (`km`, `°C`, `kg`), `+91` default phone code, Indian origin cities (Bengaluru, Chennai, Hyderabad, Mumbai, New Delhi, Kolkata, Kochi, Pune), **Jain / Vegetarian / Vegan / Non-Vegetarian** dining options, and official Indian passport/visa reference links for international trips. Optional display currencies (`USD`, `EUR`, `GBP`, `JPY`, `SGD`) are available in **Settings**.
- **Styled PDF Export** — Publication-grade A4 PDF brief generated via `fpdf2` displaying converted INR amounts with FX source/date disclaimers and Unicode normalization.
- **Honest Offline Demo Mode Fallback** — If `GOOGLE_API_KEY` is absent (or toggled off), RoamWise AI runs a clearly labeled offline sample engine so the full application can be explored immediately without fake live-AI claims.

---

## Multi-Agent Architecture

```text
User Input
   ↓
TravelCoordinator  [ADK SequentialAgent]
   ├── 1. TravelerProfileAgent      (LlmAgent → state['traveler_profile'])
   ├── 2. ParallelResearchTeam      [ADK ParallelAgent — concurrent fan-out]
   │        ├── DestinationResearchAgent  (LlmAgent + google_search → state['destination_research'])
   │        ├── ActivitiesAndFoodAgent    (LlmAgent → state['activities_food'])
   │        └── SustainabilityAgent       (LlmAgent → state['sustainability_plan'])
   ├── 3. BudgetOptimizationAgent   (LlmAgent + FunctionTools → state['budget_analysis'])
   ├── 4. FinalItineraryAgent       (LlmAgent → state['draft_itinerary'])
   └── 5. ItineraryReviewerAgent    (LlmAgent → state['review_report'])
   ↓
Validated TravelPlanResult (Pydantic v2) → SQLite + Streamlit + PDF
```

| Agent | ADK Type | State Key | Responsibility |
| --- | --- | --- | --- |
| `TravelCoordinator` | `SequentialAgent` | `root_pipeline` | Root orchestrator managing end-to-end execution order |
| `TravelerProfileAgent` | `LlmAgent` | `traveler_profile` | Extracts budget tier, constraints, pace, and interests into JSON |
| `DestinationResearchAgent` | `LlmAgent` (`google_search`) | `destination_research` | Researches highlights, hidden gems, seasonality, and map pins |
| `ActivitiesAndFoodAgent` | `LlmAgent` | `activities_food` | Curates cost-tiered experiences and dietary-aware dining |
| `SustainabilityAgent` | `LlmAgent` | `sustainability_plan` | Scores eco feasibility, low-carbon transit, and quieter alternatives |
| `BudgetOptimizationAgent` | `LlmAgent` (`FunctionTool`s) | `budget_analysis` | Calls `calculate_trip_budget` & `suggest_budget_adjustments` |
| `FinalItineraryAgent` | `LlmAgent` | `draft_itinerary` | Synthesizes clustered day-by-day Morning/Afternoon/Evening plans |
| `ItineraryReviewerAgent` | `LlmAgent` | `review_report` | Audits budget consistency, schedule conflicts, and walking distances |

---

## Technology Stack

- **Orchestration & AI:** Python 3.11+, Google ADK (`google-adk`), Gemini API (`google-genai`), Google Search grounding
- **Validation & Config:** Pydantic v2, `python-dotenv`
- **Frontend & Visuals:** Streamlit, Custom CSS, Plotly, Folium (`streamlit-folium`)
- **Storage & Export:** SQLite (`sqlite3`), `fpdf2`
- **Testing:** `pytest`

---

## Project Structure

```text
roamwise-ai/
├── app.py                     # Main Streamlit application (6 pages)
├── requirements.txt           # Stable Python dependencies
├── .env.example               # Environment configuration template
├── .gitignore
├── .streamlit/config.toml     # Dark navy & soft cream theme config
├── agents/
│   ├── coordinator.py         # Root SequentialAgent + ParallelAgent graph
│   ├── profile_agent.py
│   ├── destination_agent.py
│   ├── activities_agent.py
│   ├── sustainability_agent.py
│   ├── budget_agent.py
│   ├── itinerary_agent.py
│   └── reviewer_agent.py
├── workflows/
│   ├── travel_workflow.py     # Async Google ADK Runner & state parser
│   └── demo_engine.py         # Clearly labeled offline Demo Mode engine
├── tools/
│   ├── budget_calculator.py   # Deterministic estimators & ADK FunctionTools
│   ├── travel_data.py         # Featured destinations & curated fallback profiles
│   └── pdf_export.py          # Branded PDF itinerary generator
├── database/
│   └── storage.py             # SQLite CRUD repository
├── utils/
│   ├── config.py              # Env loading & runtime credential helpers
│   ├── schemas.py             # Pydantic v2 models
│   └── validators.py          # Input validation & budget warnings
├── assets/
│   └── styles.css             # Custom SaaS styling
└── tests/                     # Automated pytest suite
```

---

## Installation & Quick Start

```bash
# 1. Navigate to the project directory
cd roamwise-ai

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and set GOOGLE_API_KEY=<your_gemini_api_key>

# 5. Launch the Streamlit application
streamlit run app.py
```

---

## Environment Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `GOOGLE_API_KEY` | *(optional)* | Gemini API key for live Google ADK multi-agent execution. If omitted, Demo Mode activates automatically. |
| `GOOGLE_GENAI_USE_VERTEXAI` | `FALSE` | Set to `TRUE` only when routing ADK through Google Cloud Vertex AI. |
| `ROAMWISE_MODEL` | `gemini-2.5-flash` | Gemini model identifier passed to all ADK `LlmAgent`s. |
| `ROAMWISE_DB_PATH` | `data/roamwise.db` | Local SQLite database file path. |

> **Important Transparency Note:** RoamWise AI never fabricates live flight inventory, hotel room availability, reservation codes, or guaranteed real-time prices. All monetary figures are planning estimates only.

---

## Deployment

### Option A: Streamlit Community Cloud (Free Tier)
1. Push this repository to GitHub (`.env`, `.streamlit/secrets.toml`, `.venv`, and `data/*.db` are already ignored).
2. Open [share.streamlit.io](https://share.streamlit.io), sign in with GitHub, and click **New app**.
3. Select repository `pranay1306-jpg/roamwise-ai`, branch `main`, and main file path `app.py`.
4. Under **Advanced settings → Secrets**, paste the contents of `.streamlit/secrets.toml.example` with your real `GOOGLE_API_KEY` (leave unset if you want Demo Mode).
5. Click **Deploy**.

> **Free-Tier Notes:** Community Cloud sleeps idle apps after inactivity and wakes them on visit (10–30s cold start). Local SQLite (`data/roamwise.db`) lives on ephemeral container storage and resets when the container restarts/redeploys.

### Option B: Render (via included `render.yaml`)
1. Connect `pranay1306-jpg/roamwise-ai` as a **Blueprint** or **Web Service** on [render.com](https://render.com).
2. Set `GOOGLE_API_KEY` as a secret environment variable in the Render dashboard.
3. Health check is preconfigured at `/_stcore/health`.

> **Free-Tier Notes:** Render's free web tier spins down after ~15 minutes of inactivity and uses ephemeral disk unless a paid Persistent Disk or managed database is attached.

---

## Running Tests

```bash
pytest tests -v
```

---

## Screenshots

*(Add screenshots of your running deployment here for your portfolio / LinkedIn showcase:)*
- **Home Dashboard:** `docs/screenshot-home.png`
- **Plan a Trip & Live Agent Execution:** `docs/screenshot-planner.png`
- **Generated Itinerary & Folium Map:** `docs/screenshot-itinerary.png`
- **Budget Optimization Dashboard:** `docs/screenshot-budget.png`

---

## Future Improvements

- **Iterative Loop Refinement:** Add a `LoopAgent` pass allowing `FinalItineraryAgent` to automatically revise days flagged with `Warning`/`Critical` review issues.
- **Live Places & Weather APIs:** Integrate optional Google Places / Open-Meteo connectors for verified coordinates, opening hours, and seasonal averages.
- **Multi-City Routing:** Support multi-stop rail itineraries with segment-level carbon comparison.
- **Shareable Links & Calendar Export:** Add `.ics` calendar export alongside PDF briefs.
- **Currency Selector:** Support native display in USD, EUR, GBP, JPY, and INR.
