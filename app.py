"""RoamWise AI — Multi-Agent Sustainable Travel Planner (Redesigned Product UI)."""

from __future__ import annotations

import base64
import html
from datetime import date, timedelta
from pathlib import Path

import folium
from folium.plugins import AntPath
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from agents.coordinator import AGENT_ARCHITECTURE_META
from assets.animations import (
    build_agent_network_html,
    build_ambient_particles_html,
    build_budget_counters_html,
    build_editorial_hero_html,
    build_globe_html,
    build_infinity_badge_html,
)
from database.storage import TripStorage
from tools.pdf_export import generate_itinerary_pdf
from tools.travel_data import FEATURED_DESTINATIONS, get_visa_guidance_for_india
from utils.config import get_config
from utils.currency import (
    INDIA_DEFAULTS,
    INDIAN_ORIGIN_CITIES,
    SUPPORTED_CURRENCIES,
    convert_from_usd,
    convert_to_usd,
    format_date_in,
    format_inr_compact,
    format_money,
    get_exchange_rates,
    is_domestic_india,
)
from utils.schemas import TravelPlanResult
from utils.validators import get_budget_warnings, validate_trip_inputs
from workflows.travel_workflow import run_travel_planning_sync

APP_DIR = Path(__file__).resolve().parent
STYLES_PATH = APP_DIR / "assets" / "styles.css"
PHOTOS_DIR = APP_DIR / "assets" / "destinations"

PAGES = [
    "Home",
    "Plan a Trip",
    "My Itineraries",
    "Explore Destinations",
    "Budget Overview",
    "AI Planning Activity",
    "Settings",
]

INTEREST_OPTIONS = [
    "Culture",
    "Local Food",
    "Nature",
    "History",
    "Architecture",
    "Adventure",
    "Wellness",
    "Photography",
    "Art",
    "Shopping",
    "Nightlife",
    "Hidden Gems",
]

TRAVEL_STYLES = [
    "Balanced",
    "Budget Backpacker",
    "Cultural Immersion",
    "Eco & Slow Travel",
    "Comfort Explorer",
    "Luxury Escape",
    "Adventure & Outdoors",
    "Culinary Focus",
]

FOOD_OPTIONS = [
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

COMPANION_MODES = ["Couple", "Family", "Friends", "Solo"]

ACCOMMODATION_OPTIONS = [
    "Hostel / Guesthouse",
    "Boutique Eco-Lodge",
    "Budget Hotel",
    "Mid-Range Hotel",
    "Serviced Apartment",
    "Resort / Luxury Stay",
]

# Muted natural palette for Plotly financial visualizations
CHART_PALETTE = [
    "#285C45",  # Forest green
    "#C77B5B",  # Muted terracotta
    "#6B8F7C",  # Sage mid
    "#4B5952",  # Charcoal sage
    "#B9C7BC",  # Soft sage
    "#CBBCA6",  # Warm sand
]

PHOTO_SLUG_MAP: dict[str, str] = {
    "kyoto": "kyoto",
    "japan": "kyoto",
    "lisbon": "lisbon",
    "portugal": "lisbon",
    "ubud": "bali",
    "bali": "bali",
    "indonesia": "bali",
    "jaipur": "jaipur",
    "india": "jaipur",
    "oaxaca": "oaxaca",
    "mexico": "oaxaca",
    "reykjavik": "reykjavik",
    "iceland": "reykjavik",
    "paris": "paris",
    "france": "paris",
    "tokyo": "tokyo",
    "rome": "rome",
    "italy": "rome",
    "barcelona": "barcelona",
    "spain": "barcelona",
}

FALLBACK_SVG_DATA_URI = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 800 480'>"
    "<rect width='800' height='480' fill='%23E7EEE8'/>"
    "<path d='M0 360 Q220 260 440 340 T800 300 L800 480 L0 480 Z' fill='%23CBD8CE'/>"
    "<path d='M0 400 Q260 320 520 385 T800 360 L800 480 L0 480 Z' fill='%23285C45' opacity='0.18'/>"
    "</svg>"
)

BRAND_ICON_SVG = (
    '<svg width="26" height="26" viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg">'
    '<circle cx="64" cy="64" r="42" fill="none" stroke="#B89B6A" stroke-width="6"/>'
    '<polygon points="64,26 78,64 64,56 50,64" fill="#B89B6A"/>'
    '<polygon points="64,102 78,64 64,72 50,64" fill="#F8F7F0"/>'
    '<circle cx="64" cy="64" r="6" fill="#234B3A" stroke="#F8F7F0" stroke-width="3"/>'
    "</svg>"
)
FAVICON_PATH = APP_DIR / "assets" / "favicon.png"


def esc(text: object) -> str:
    return html.escape(str(text or ""))


def flatten_html(markup: str) -> str:
    """Strip leading indentation and blank lines so Markdown never renders HTML as code."""
    return "".join(line.strip() for line in markup.splitlines() if line.strip())


def render_html(markup: str, target=None) -> None:
    """Safely render raw HTML markup in Streamlit without indented code-block bugs."""
    dest = st if target is None else target
    dest.markdown(flatten_html(markup), unsafe_allow_html=True)


def load_styles() -> None:
    if STYLES_PATH.exists():
        css = STYLES_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    render_html(build_ambient_particles_html())


@st.cache_data(show_spinner=False)
def _load_photo_data_uri(slug: str) -> str:
    """Read a local verified destination photograph as a data URI with graceful fallback."""
    path = PHOTOS_DIR / f"{slug}.jpg"
    if not path.exists():
        path = PHOTOS_DIR / "default.jpg"
    if not path.exists():
        return FALLBACK_SVG_DATA_URI
    try:
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:image/jpeg;base64,{encoded}"
    except Exception:
        return FALLBACK_SVG_DATA_URI


def get_destination_photo(destination: str) -> str:
    dest_l = (destination or "").lower()
    for token, slug in PHOTO_SLUG_MAP.items():
        if token in dest_l:
            return _load_photo_data_uri(slug)
    return _load_photo_data_uri("default")


def split_city_country(full_name: str) -> tuple[str, str]:
    parts = [p.strip() for p in full_name.split(",", 1)]
    if len(parts) == 2:
        return parts[0], parts[1]
    return full_name, ""


def init_state() -> None:
    defaults = {
        "nav_page": "Home",
        "current_plan": None,
        "api_key_override": "",
        "force_demo": False,
        "prefill_destination": "Kyoto, Japan",
        "prefill_interests": ["Culture", "Local Food", "Nature", "Photography"],
        "prefill_budget": 2400,
        "saved_banner": "",
        "dismiss_onboarding": False,
        "pref_auto_save": True,
        "pref_default_style": "Balanced",
        "pref_currency": INDIA_DEFAULTS["currency"],
        "pref_country": INDIA_DEFAULTS["country"],
        "pref_timezone": INDIA_DEFAULTS["timezone"],
        "pref_date_format": INDIA_DEFAULTS["date_format"],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def active_currency() -> str:
    code = str(st.session_state.get("pref_currency", "INR")).upper()
    return code if code in SUPPORTED_CURRENCIES else "INR"


def active_date_format() -> str:
    return str(st.session_state.get("pref_date_format", "DD-MM-YYYY"))


def money(amount_usd: float, decimals: int = 0) -> str:
    return format_money(amount_usd, currency=active_currency(), snapshot=get_exchange_rates(), decimals=decimals)


def fmt_date(value: object) -> str:
    return format_date_in(value, date_format=active_date_format())


def go_to(page_name: str) -> None:
    st.session_state["nav_page"] = page_name
    st.rerun()


def render_page_header(title: str, subtitle: str) -> None:
    render_html(f"""
        <div class="rw-page-header rw-page-enter">
          <h1 class="rw-page-title">{esc(title)}</h1>
          <p class="rw-page-sub">{esc(subtitle)}</p>
        </div>
        """)


def render_destination_card(dest: dict, key_prefix: str, idx: int) -> None:
    city, country = split_city_country(dest["name"])
    photo_uri = get_destination_photo(dest["name"])
    est_start = int(dest["typical_daily_usd"] * 5)
    stagger_cls = f"rw-stagger-{(idx % 6) + 1}"
    render_html(f"""
        <div class="rw-photo-card {stagger_cls}">
          <div class="rw-photo-wrap">
            <img src="{photo_uri}" alt="{esc(dest['name'])}" loading="lazy" />
            <div class="rw-photo-overlay"></div>
          </div>
          <div class="rw-photo-body">
            <div class="rw-photo-top">
              <div class="rw-photo-title">{esc(city)}</div>
              <span class="rw-tag rw-tag-sage">{esc(dest['badge'])}</span>
            </div>
            <div class="rw-photo-country">{esc(country or dest['region'])}</div>
            <div class="rw-photo-desc">{esc(dest['tagline'])}</div>
            <div class="rw-photo-meta">
              <span>Best: {esc(dest['best_season'])}</span>
              <span class="rw-photo-price">From ~{esc(money(est_start))} / 5 days</span>
            </div>
          </div>
        </div>
        """)
    if st.button(f"Explore {city}", key=f"{key_prefix}_{idx}", width="stretch"):
        st.session_state["prefill_destination"] = dest["name"]
        st.session_state["prefill_interests"] = dest["default_interests"]
        st.session_state["prefill_budget"] = int(dest["typical_daily_usd"] * 5 * 2)
        go_to("Plan a Trip")


def render_sidebar(storage: TripStorage):
    with st.sidebar:
        render_html(f"""
            <div class="rw-brand">
              <div class="rw-brand-mark">{BRAND_ICON_SVG}</div>
              <div>
                <div class="rw-brand-name">RoamWise</div>
                <div class="rw-brand-tag">Travel Planning</div>
              </div>
            </div>
            """)
        st.markdown("---")

        current_page = st.session_state["nav_page"]
        if current_page not in PAGES:
            current_page = "Home"

        selected = st.radio(
            "Navigation",
            PAGES,
            index=PAGES.index(current_page),
            label_visibility="collapsed",
        )
        if selected != st.session_state["nav_page"]:
            st.session_state["nav_page"] = selected
            st.rerun()

        st.markdown("---")

        # Engine status computed cleanly without cluttering the sidebar
        key_override = st.session_state["api_key_override"]
        config = get_config(api_key_override=key_override if key_override.strip() else None)
        if not config.has_valid_api_key:
            st.session_state["force_demo"] = True

        is_live = config.has_valid_api_key and not st.session_state["force_demo"]
        dot_cls = "rw-dot-live" if is_live else "rw-dot-demo"
        mode_text = f"Live AI ({config.model_name})" if is_live else "Demo mode"

        render_html(f'<div class="rw-status-row"><span class="rw-dot {dot_cls}"></span>{esc(mode_text)}</div>')

        with st.expander("Engine configuration", expanded=False):
            key_input = st.text_input(
                "Gemini API Key",
                value=st.session_state["api_key_override"],
                type="password",
                help="Optional override for GOOGLE_API_KEY in .env.",
                placeholder="AIza...",
                key="sidebar_api_key",
            )
            st.session_state["api_key_override"] = key_input
            config = get_config(api_key_override=key_input if key_input.strip() else None)
            if config.has_valid_api_key:
                force_demo = st.toggle(
                    "Use Demo Mode",
                    value=st.session_state["force_demo"],
                    key="sidebar_demo_toggle",
                )
                st.session_state["force_demo"] = force_demo
            else:
                st.caption("No key detected. Demo mode runs locally with sample data.")

        trip_count = storage.count_trips()
        st.caption(f"{trip_count} saved {'itinerary' if trip_count == 1 else 'itineraries'} in library")

    return config


# -------------------------------------------------------------------------
# PAGE 1: Home Dashboard
# -------------------------------------------------------------------------
def page_home(storage: TripStorage, config) -> None:
    vignettes = [
        {"src": get_destination_photo(FEATURED_DESTINATIONS[0]["name"]), "label": "Kyoto"},
        {"src": get_destination_photo(FEATURED_DESTINATIONS[1]["name"]), "label": "Lisbon"},
    ]
    hero_html = build_editorial_hero_html(FEATURED_DESTINATIONS, vignettes=vignettes, height=495)
    st.iframe(hero_html, height=504)

    cta_sp1, cta1, cta2, cta_sp2 = st.columns([0.6, 1.9, 1.9, 0.6])
    with cta1:
        if st.button("Plan your journey", type="primary", width="stretch", key="hero_plan_btn"):
            go_to("Plan a Trip")
    with cta2:
        if st.button("Explore destinations", type="secondary", width="stretch", key="hero_explore_btn"):
            go_to("Explore Destinations")

    render_html('<div class="rw-route-rule"></div>')

    # First-time user onboarding strip (auto-hidden once trips exist or dismissed)
    recent_trips = storage.list_trips(limit=12)
    if not recent_trips and not st.session_state.get("dismiss_onboarding"):
        o1, o2 = st.columns([4.6, 1.4])
        with o1:
            render_html("""
                <div class="rw-onboard">
                  <div>
                    <div class="rw-onboard-step-num">Step 1</div>
                    <div class="rw-onboard-title">Choose a destination</div>
                    <div class="rw-onboard-desc">Pick a curated place below or enter any city in Plan a Trip.</div>
                  </div>
                  <div>
                    <div class="rw-onboard-step-num">Step 2</div>
                    <div class="rw-onboard-title">Set budget &amp; pace</div>
                    <div class="rw-onboard-desc">Eight ADK agents balance research, dining, sustainability, and cost.</div>
                  </div>
                  <div>
                    <div class="rw-onboard-step-num">Step 3</div>
                    <div class="rw-onboard-title">Save &amp; export</div>
                    <div class="rw-onboard-desc">Inspect your route map, budget charts, and download a PDF brief.</div>
                  </div>
                </div>
                """)
        with o2:
            if st.button("Got it", key="dismiss_ob_btn", type="secondary", width="stretch"):
                st.session_state["dismiss_onboarding"] = True
                st.rerun()

    # Editorial alternating showcase of featured destinations
    render_html('<div class="rw-ed-eyebrow" style="margin-top:0.8rem;">Curated Collection</div>')
    d_head, d_link = st.columns([3.6, 1])
    with d_head:
        render_html('<div class="rw-ed-title" style="font-size:1.85rem;margin-bottom:0.8rem;">Destinations worth slowing down for</div>')
    with d_link:
        if st.button("View all", type="secondary", width="stretch", key="home_view_all_dest"):
            go_to("Explore Destinations")

    for idx, dest in enumerate(FEATURED_DESTINATIONS[:3]):
        city, country = split_city_country(dest["name"])
        photo_uri = get_destination_photo(dest["name"])
        est_start = int(dest["typical_daily_usd"] * 5)
        img_html = f'<div class="rw-ed-photo-frame"><img src="{photo_uri}" alt="{esc(dest["name"])}" loading="lazy"/></div>'
        copy_html = (
            f'<div style="padding:0.9rem 0;">'
            f'<div class="rw-ed-eyebrow">{esc(dest["badge"])}</div>'
            f'<div class="rw-ed-title">{esc(city)}</div>'
            f'<div class="rw-ed-country">{esc(country or dest["region"])}</div>'
            f'<div class="rw-ed-desc">{esc(dest["tagline"])}</div>'
            f'<div class="rw-ed-meta">'
            f'<span>Est. from <strong>{esc(money(est_start))}</strong> / 5 days</span>'
            f'<span>Best season: <strong>{esc(dest["best_season"])}</strong></span>'
            f'<span>Eco score: <strong>{dest["eco_score"]}/100</strong></span>'
            f'</div>'
            f'</div>'
        )
        if idx % 2 == 0:
            col_a, col_b = st.columns([1.25, 1.0], gap="large")
            with col_a:
                render_html(img_html)
            with col_b:
                render_html(copy_html)
                if st.button(f"Explore {city}", key=f"home_ed_{idx}", type="secondary"):
                    st.session_state["prefill_destination"] = dest["name"]
                    st.session_state["prefill_interests"] = dest["default_interests"]
                    st.session_state["prefill_budget"] = int(dest["typical_daily_usd"] * 5 * 2)
                    go_to("Plan a Trip")
        else:
            col_a, col_b = st.columns([1.0, 1.25], gap="large")
            with col_a:
                render_html(copy_html)
                if st.button(f"Explore {city}", key=f"home_ed_{idx}", type="secondary"):
                    st.session_state["prefill_destination"] = dest["name"]
                    st.session_state["prefill_interests"] = dest["default_interests"]
                    st.session_state["prefill_budget"] = int(dest["typical_daily_usd"] * 5 * 2)
                    go_to("Plan a Trip")
            with col_b:
                render_html(img_html)
        if idx < 2:
            render_html('<div class="rw-ed-divider"></div>')

    render_html("<div style='height:1.2rem;'></div>")

    # Real data-driven lower section: Upcoming / Recent / Saved Itineraries
    today_iso = date.today().isoformat()
    upcoming = [t for t in recent_trips if t["start_date"] >= today_iso]

    left_col, right_col = st.columns([1.85, 1.15])
    with left_col:
        st.markdown("### Recent itineraries")
        if not recent_trips:
            render_html("""
                <div class="rw-card">
                  <div style="font-weight:600;margin-bottom:0.25rem;">No itineraries saved yet</div>
                  <div style="font-size:0.86rem;color:#777C76;">
                    Start from one of the destinations above or enter your own route and budget to build your first trip.
                  </div>
                </div>
                """)
        else:
            for row in recent_trips[:4]:
                mode_lbl = "Live AI" if row["mode"] == "live_adk" else "Demo"
                mode_cls = "rw-tag-sage" if row["mode"] == "live_adk" else "rw-tag-terra"
                c1, c2 = st.columns([4.1, 1.0])
                with c1:
                    render_html(f"""
                        <div class="rw-list-row">
                          <div>
                            <div style="font-weight:600;font-size:0.92rem;color:#252824;">{esc(row['title'])}</div>
                            <div style="font-size:0.8rem;color:#777C76;margin-top:0.15rem;">
                              {esc(row['origin'])} to {esc(row['destination'])} &middot; {row['duration_days']} days &middot; {row['travelers']} traveller{'s' if row['travelers']>1 else ''} &middot; {esc(fmt_date(row['start_date']))}
                            </div>
                          </div>
                          <div style="text-align:right;white-space:nowrap;">
                            <div style="font-size:0.86rem;font-weight:600;color:#252824;">{esc(money(row['estimated_total_usd']))}</div>
                            <span class="rw-tag {mode_cls}">{mode_lbl}</span>
                          </div>
                        </div>
                        """)
                with c2:
                    st.write("")
                    if st.button("Open", key=f"home_open_{row['plan_id']}", width="stretch"):
                        loaded = storage.get_trip(row["plan_id"])
                        if loaded:
                            st.session_state["current_plan"] = loaded
                            go_to("My Itineraries")

    with right_col:
        st.markdown("### Upcoming travel plans")
        if upcoming:
            for row in upcoming[:3]:
                render_html(f"""
                    <div class="rw-card" style="padding:0.85rem 1rem;margin-bottom:0.5rem;">
                      <div style="font-size:0.78rem;color:#285C45;font-weight:600;">{esc(fmt_date(row['start_date']))} &ndash; {esc(fmt_date(row['end_date']))}</div>
                      <div style="font-weight:600;font-size:0.93rem;margin:0.12rem 0;">{esc(row['destination'])}</div>
                      <div style="font-size:0.8rem;color:#777C76;">Budget {esc(money(row['user_budget_usd']))} &middot; Eco score {row['eco_score']}/100</div>
                    </div>
                    """)
        else:
            render_html("""
                <div class="rw-card-subtle">
                  <div style="font-size:0.86rem;font-weight:600;margin-bottom:0.2rem;">Nothing scheduled yet</div>
                  <div style="font-size:0.82rem;color:#777C76;">Future-dated saved itineraries appear here automatically.</div>
                </div>
                """)

        active = st.session_state.get("current_plan")
        if active:
            render_html(f"""
                <div class="rw-card" style="padding:0.85rem 1rem;">
                  <div style="font-size:0.76rem;color:#777C76;font-weight:500;">Currently open</div>
                  <div style="font-weight:600;font-size:0.9rem;margin:0.15rem 0 0.45rem 0;">{esc(active.request.destination)} ({active.request.duration_days} days)</div>
                </div>
                """)
            if st.button("Resume itinerary", type="secondary", width="stretch", key="home_resume"):
                go_to("My Itineraries")


# -------------------------------------------------------------------------
# PAGE: Explore Destinations
# -------------------------------------------------------------------------
def page_explore() -> None:
    render_page_header(
        "Explore destinations",
        "Curated places selected for walkability, cultural depth, and lower environmental impact.",
    )

    regions = ["All regions"] + sorted({d["region"] for d in FEATURED_DESTINATIONS})
    categories = ["All styles", "Cultural", "Nature & Eco", "Culinary", "History"]
    f1, f2, f3 = st.columns([2.0, 1.15, 1.15])
    with f1:
        search = st.text_input("Search destinations", placeholder="City, country, or interest...")
    with f2:
        region = st.selectbox("Region", regions)
    with f3:
        category = st.selectbox("Category", categories)

    items = FEATURED_DESTINATIONS
    if region != "All regions":
        items = [d for d in items if d["region"] == region]
    if category != "All styles":
        cat_key = category.split()[0].lower()
        items = [
            d for d in items
            if cat_key in d["badge"].lower()
            or any(cat_key in i.lower() or ("food" in i.lower() and cat_key == "culinary") for i in d["default_interests"])
            or (cat_key == "nature" and d["eco_score"] >= 82)
        ]
    if search.strip():
        q = search.strip().lower()
        items = [
            d for d in items
            if q in d["name"].lower()
            or q in d["tagline"].lower()
            or any(q in i.lower() for i in d["default_interests"])
        ]

    if not items:
        st.info("No featured destinations match that filter. Try clearing your search or plan any custom destination.")
        if st.button("Plan a custom trip", type="primary"):
            go_to("Plan a Trip")
        return

    cols = st.columns(3)
    for idx, dest in enumerate(items):
        with cols[idx % 3]:
            render_destination_card(dest, "explore", idx)
            with st.expander("Destination details", expanded=False):
                st.caption(f"Sustainability score: **{dest['eco_score']}/100** · Est. **{money(dest['typical_daily_usd'])}/day**")
                st.caption("Highlights: " + ", ".join(dest["default_interests"]))
                st.caption(f"Ideal window: {dest['best_season']}")


# -------------------------------------------------------------------------
# PAGE 2: Plan a Trip
# -------------------------------------------------------------------------
def page_plan_trip(storage: TripStorage, config) -> None:
    render_page_header(
        "Plan a trip",
        "Tell us where you are heading, your budget, and how you like to travel. We will coordinate a complete itinerary for you.",
    )

    if config.is_demo_mode or st.session_state["force_demo"]:
        render_html('<div class="rw-notice"><strong>Demo mode active.</strong> Plans are generated with local curated data and deterministic budget calculations rather than live Gemini calls. You can add a Gemini API key in <strong>Settings</strong> at any time.</div>')

    render_html("""
        <div class="rw-stepper">
          <div class="rw-step-pill rw-step-pill-active"><strong>1</strong>Route &amp; dates</div>
          <div class="rw-step-pill rw-step-pill-active"><strong>2</strong>Budget &amp; preferences</div>
          <div class="rw-step-pill"><strong>3</strong>Generate &amp; review</div>
        </div>
        """)

    default_start = date.today() + timedelta(days=30)
    default_end = default_start + timedelta(days=4)

    with st.form("trip_planner_form", clear_on_submit=False):
        render_html('<div class="rw-form-section-title rw-form-section-title-first">Route</div>')
        col1, col2 = st.columns(2)
        with col1:
            origin_pick = st.selectbox(
                "Where are you travelling from?",
                INDIAN_ORIGIN_CITIES + ["Other city (type below)"],
                index=0,
            )
            origin_custom = st.text_input(
                "Custom departure city (if Other)",
                value="",
                placeholder="e.g., London, UK or Singapore",
                label_visibility="collapsed",
            )
            origin = origin_custom.strip() if (origin_pick.startswith("Other") or origin_custom.strip()) else origin_pick
        with col2:
            destination = st.text_input(
                "Where would you like to go?",
                value=st.session_state.get("prefill_destination", "Kyoto, Japan"),
                placeholder="e.g., Lisbon, Portugal",
            )

        render_html('<div class="rw-form-section-title">Travel dates and travellers</div>')
        d1, d2, d3, d4 = st.columns([1.15, 1.15, 0.85, 0.95])
        with d1:
            start_date = st.date_input("Start date", value=default_start, format="DD/MM/YYYY")
        with d2:
            end_date = st.date_input("End date", value=default_end, format="DD/MM/YYYY")
        with d3:
            travelers = st.number_input("Travellers", min_value=1, max_value=20, value=2, step=1)
        with d4:
            companion_mode = st.selectbox("Group type", COMPANION_MODES, index=0)

        fx_snap = get_exchange_rates()
        cur = active_currency()
        cur_sym = SUPPORTED_CURRENCIES[cur]["symbol"]
        render_html('<div class="rw-form-section-title">Budget</div>')
        if cur == "INR":
            default_inr = int(round(convert_from_usd(st.session_state.get("prefill_budget", 2400), "INR", fx_snap) / 5000) * 5000)
            budget_input = st.slider(
                "Total budget for all travellers (INR ₹)",
                min_value=15000,
                max_value=1500000,
                value=max(15000, min(1500000, default_inr)),
                step=5000,
                format="₹%d",
            )
            st.caption(f"Selected: **{format_inr_compact(budget_input)}** · {fx_snap.disclaimer('INR')}")
            total_budget = round(convert_to_usd(budget_input, "INR", fx_snap), 2)
        else:
            default_local = int(round(convert_from_usd(st.session_state.get("prefill_budget", 2400), cur, fx_snap) / 100) * 100)
            local_max = int(round(convert_from_usd(20000, cur, fx_snap) / 100) * 100)
            local_min = max(100, int(round(convert_from_usd(300, cur, fx_snap) / 50) * 50))
            budget_input = st.slider(
                f"Total budget for all travellers ({cur})",
                min_value=local_min,
                max_value=max(local_min + 500, local_max),
                value=max(local_min, min(local_max, default_local)),
                step=100,
                format=f"{cur_sym}%d",
            )
            st.caption(fx_snap.disclaimer(cur))
            total_budget = round(convert_to_usd(budget_input, cur, fx_snap), 2)

        render_html('<div class="rw-form-section-title">Travel and stay preferences</div>')
        s1, s2, s3 = st.columns(3)
        default_style = st.session_state.get("pref_default_style", "Balanced")
        style_idx = TRAVEL_STYLES.index(default_style) if default_style in TRAVEL_STYLES else 0
        with s1:
            travel_style = st.selectbox("Travel style", TRAVEL_STYLES, index=style_idx)
        with s2:
            food_pref = st.selectbox("Food", FOOD_OPTIONS, index=0)
        with s3:
            accommodation_pref = st.selectbox("Accommodation", ACCOMMODATION_OPTIONS, index=3)

        render_html('<div class="rw-form-section-title">Activities and interests</div>')
        default_interests = [
            i for i in st.session_state.get("prefill_interests", ["Culture", "Local Food", "Nature"])
            if i in INTEREST_OPTIONS
        ] or ["Culture", "Local Food"]
        interests = st.multiselect(
            "Select the experiences you enjoy most",
            INTEREST_OPTIONS,
            default=default_interests,
        )

        special_notes = st.text_area(
            "Additional notes (optional)",
            placeholder="e.g., prefer scenic rail routes, relaxed mornings, travelling with children...",
            height=78,
        )

        b_left, b_right = st.columns([1.5, 1.2])
        with b_left:
            auto_save = st.checkbox("Save generated itinerary to my library", value=bool(st.session_state.get("pref_auto_save", True)))
        with b_right:
            submitted = st.form_submit_button("Generate travel plan", width="stretch")

    if submitted:
        req, errors = validate_trip_inputs(
            origin=origin,
            destination=destination,
            start_date=start_date,
            end_date=end_date,
            travelers=int(travelers),
            total_budget_usd=float(total_budget),
            travel_style=travel_style,
            interests=interests,
            food_preferences=food_pref,
            accommodation_pref=accommodation_pref,
            special_notes=f"[{companion_mode} trip · Display currency: {active_currency()}] {special_notes}".strip(),
        )
        if errors:
            for err in errors:
                st.error(err)
            return

        assert req is not None
        for warn in get_budget_warnings(req):
            st.warning(warn)

        st.markdown("### Generating itinerary")
        status_container = st.status("Running multi-agent planning workflow...", expanded=True)
        live_rows: dict[str, str] = {m["agent_name"]: "pending" for m in AGENT_ARCHITECTURE_META}
        network_slot = st.empty()
        board = st.empty()

        def _render_board() -> None:
            with network_slot.container():
                st.iframe(
                    build_agent_network_html(AGENT_ARCHITECTURE_META, trace_map={}, live_states=live_rows),
                    height=366,
                )
            rows_html = []
            for m in AGENT_ARCHITECTURE_META:
                state_val = live_rows.get(m["agent_name"], "pending")
                dot_cls = "rw-dot-live" if state_val == "completed" else ("rw-dot-demo" if state_val == "running" else "rw-dot-idle")
                state_lbl = state_val.capitalize()
                rows_html.append(
                    f'<div class="rw-list-row" style="padding:0.48rem 0.85rem;margin-bottom:0.3rem;">'
                    f'<span style="font-size:0.86rem;font-weight:500;">{esc(m["label"])}'
                    f' <span style="color:#777C76;font-weight:400;">&middot; {esc(m["stage"])}</span></span>'
                    f'<span class="rw-status-row"><span class="rw-dot {dot_cls}"></span>{esc(state_lbl)}</span>'
                    f"</div>"
                )
            render_html("".join(rows_html), target=board)

        def on_progress(agent_name: str, state: str, message: str) -> None:
            live_rows[agent_name] = state
            if state == "completed":
                status_container.write(f"**{agent_name}** completed: {message}")
            elif state == "running":
                status_container.write(f"**{agent_name}** started")
            _render_board()

        _render_board()
        live_rows["TravelCoordinator"] = "running"
        _render_board()

        plan = run_travel_planning_sync(
            req=req,
            config=config,
            force_demo=bool(st.session_state["force_demo"]),
            allow_demo_fallback=True,
            progress_callback=on_progress,
        )
        live_rows["TravelCoordinator"] = "completed"
        _render_board()

        status_container.update(
            label=f"Finished planning: {plan.title}",
            state="complete",
            expanded=False,
        )

        st.session_state["current_plan"] = plan
        if auto_save:
            storage.save_trip(plan)
            st.session_state["saved_banner"] = "Saved to My Itineraries."
        go_to("My Itineraries")


# -------------------------------------------------------------------------
# PAGE 3: AI Planning Activity (Technical Monitoring Dashboard)
# -------------------------------------------------------------------------
def page_process() -> None:
    render_page_header(
        "AI planning activity",
        "Execution trace and state handoffs across the eight Google ADK agents coordinating your trip.",
    )

    plan: TravelPlanResult | None = st.session_state.get("current_plan")
    trace_map = {ev.agent_name: ev for ev in (plan.agent_trace if plan else [])}

    # Animated 8-agent infinity network rendered in an isolated iframe (no Markdown/DOMPurify issues)
    st.iframe(
        build_agent_network_html(AGENT_ARCHITECTURE_META, trace_map=trace_map),
        height=366,
    )

    if not plan:
        render_html('<div class="rw-notice-sage rw-notice">No execution trace yet. Generate a trip on <strong>Plan a Trip</strong> to inspect real statuses, timings, and state outputs.</div>')
    else:
        total_ms = sum(ev.duration_ms for ev in plan.agent_trace if ev.agent_name != "TravelCoordinator")
        mode_lbl = "Live Google ADK" if plan.mode == "live_adk" else "Demo mode (offline)"
        render_html(f"""
            <div class="rw-stat-strip">
              <div class="rw-stat-cell">
                <div class="rw-stat-label">Execution mode</div>
                <div class="rw-stat-value" style="font-size:1.05rem;">{esc(mode_lbl)}</div>
                <div class="rw-stat-hint">Model: {esc(plan.model_used)}</div>
              </div>
              <div class="rw-stat-cell">
                <div class="rw-stat-label">Agents recorded</div>
                <div class="rw-stat-value">{len(trace_map)} / {len(AGENT_ARCHITECTURE_META)}</div>
                <div class="rw-stat-hint">Unique session keys</div>
              </div>
              <div class="rw-stat-cell">
                <div class="rw-stat-label">Recorded runtime</div>
                <div class="rw-stat-value">{total_ms / 1000:.2f}s</div>
                <div class="rw-stat-hint">Sum of sub-agent stages</div>
              </div>
              <div class="rw-stat-cell">
                <div class="rw-stat-label">Last run</div>
                <div class="rw-stat-value" style="font-size:1rem;">{esc(plan.created_at.replace('T', ' '))}</div>
                <div class="rw-stat-hint">Plan ID: {esc(plan.plan_id)}</div>
              </div>
            </div>
            """)

    render_html("""
        <div class="rw-agent-header">
          <div>Agent</div>
          <div>Responsibility &amp; output</div>
          <div>Status</div>
          <div style="text-align:right;">Duration</div>
        </div>
        """)

    for meta in AGENT_ARCHITECTURE_META:
        ev = trace_map.get(meta["agent_name"])
        if ev:
            status_html = '<span class="rw-tag rw-tag-sage">Completed</span>'
            dur_html = f"{ev.duration_ms} ms"
            summary_html = f'<div class="rw-agent-summary">{esc(ev.summary)}</div>'
        else:
            status_html = '<span class="rw-tag">Idle</span>'
            dur_html = "&mdash;"
            summary_html = ""

        render_html(f"""
            <div class="rw-agent-row">
              <div>
                <div class="rw-agent-name">{esc(meta['label'])}</div>
                <div class="rw-agent-key">{esc(meta['output_key'])}</div>
              </div>
              <div>
                <div class="rw-agent-desc">{esc(meta['role'])}</div>
                {summary_html}
              </div>
              <div>{status_html}</div>
              <div style="text-align:right;font-size:0.84rem;font-weight:500;color:#252824;">{dur_html}</div>
            </div>
            """)

    if plan and plan.raw_agent_outputs:
        render_html("<div style='height:0.6rem;'></div>")
        with st.expander("Inspect shared session state payloads (JSON)", expanded=False):
            selected_key = st.selectbox("Session state key", list(plan.raw_agent_outputs.keys()))
            st.code(plan.raw_agent_outputs[selected_key], language="json")


# -------------------------------------------------------------------------
# PAGE 4: Generated Itinerary (My Itineraries)
# -------------------------------------------------------------------------
def _render_folium_map(plan: TravelPlanResult) -> None:
    if not plan.map_locations:
        st.info("No map coordinates available for this trip.")
        return

    avg_lat = sum(p.lat for p in plan.map_locations) / len(plan.map_locations)
    avg_lon = sum(p.lon for p in plan.map_locations) / len(plan.map_locations)
    m = folium.Map(location=[avg_lat, avg_lon], zoom_start=12, tiles="OpenStreetMap")

    color_map = {
        "Attraction": "darkgreen",
        "Dining": "orange",
        "Hidden Gem": "green",
        "Transit": "cadetblue",
        "Stay": "gray",
    }
    route_points = []
    for loc in plan.map_locations:
        route_points.append((loc.lat, loc.lon))
        popup_html = (
            f"<b>{esc(loc.name)}</b><br>"
            f"<i>{esc(loc.category)}" + (f" &middot; Day {loc.day}" if loc.day else "") + "</i><br>"
            f"{esc(loc.description)}"
        )
        folium.Marker(
            [loc.lat, loc.lon],
            popup=folium.Popup(popup_html, max_width=240),
            tooltip=f"{loc.name} ({loc.category})",
            icon=folium.Icon(color=color_map.get(loc.category, "darkgreen"), icon="map-marker"),
        ).add_to(m)

    if len(route_points) >= 2:
        AntPath(
            locations=route_points,
            color="#285C45",
            pulse_color="#C77B5B",
            weight=3,
            delay=1200,
            dash_array=[10, 18],
            opacity=0.82,
        ).add_to(m)

    st_folium(m, width=None, height=400, returned_objects=[])


def _render_saved_library_section(storage: TripStorage, compact_header: bool = False) -> None:
    trips = storage.list_trips(limit=100)
    if not compact_header:
        st.markdown("### Saved itineraries")
    if not trips:
        render_html("""
            <div class="rw-card">
              <div style="font-weight:600;margin-bottom:0.2rem;">Your itinerary library is empty</div>
              <div style="font-size:0.86rem;color:#777C76;">Plan a trip to save it here for later access and PDF export.</div>
            </div>
            """)
        return

    sf1, sf2, sf3 = st.columns([2.0, 1.1, 1.1])
    with sf1:
        query = st.text_input("Search saved trips", placeholder="Destination, origin, or title...")
    with sf2:
        status_filter = st.selectbox("Filter", ["All trips", "Upcoming", "Live AI", "Demo mode"])
    with sf3:
        sort_by = st.selectbox("Sort by", ["Newest", "Start date", "Budget: Low to high", "Eco score"])

    today_iso = date.today().isoformat()
    if status_filter == "Upcoming":
        trips = [t for t in trips if t["start_date"] >= today_iso]
    elif status_filter == "Live AI":
        trips = [t for t in trips if t["mode"] == "live_adk"]
    elif status_filter == "Demo mode":
        trips = [t for t in trips if t["mode"] != "live_adk"]

    if query.strip():
        q = query.lower().strip()
        trips = [
            t for t in trips
            if q in t["title"].lower() or q in t["destination"].lower() or q in t["origin"].lower()
        ]

    if sort_by == "Start date":
        trips = sorted(trips, key=lambda t: t["start_date"])
    elif sort_by == "Budget: Low to high":
        trips = sorted(trips, key=lambda t: t["user_budget_usd"])
    elif sort_by == "Eco score":
        trips = sorted(trips, key=lambda t: t["eco_score"], reverse=True)

    st.caption(f"{len(trips)} matching {'itinerary' if len(trips) == 1 else 'itineraries'}")

    for row in trips:
        photo_uri = get_destination_photo(row["destination"])
        mode_lbl = "Live AI" if row["mode"] == "live_adk" else "Demo mode"
        mode_cls = "rw-tag-sage" if row["mode"] == "live_adk" else "rw-tag-terra"

        render_html('<div class="rw-card" style="padding:0.85rem 1rem;margin-bottom:0.65rem;">')
        c_img, c_info, c_act1, c_act2, c_act3 = st.columns([1.15, 2.85, 0.9, 1.0, 0.78])
        with c_img:
            render_html(f'<img class="rw-trip-thumb" src="{photo_uri}" alt="{esc(row["destination"])}" loading="lazy" />')
        with c_info:
            render_html(f"""
                <div style="padding:0.15rem 0;">
                  <div style="display:flex;align-items:center;gap:0.5rem;flex-wrap:wrap;">
                    <span style="font-weight:600;font-size:0.98rem;color:#252824;">{esc(row['destination'])}</span>
                    <span class="rw-tag {mode_cls}">{mode_lbl}</span>
                  </div>
                  <div style="font-size:0.84rem;color:#777C76;margin-top:0.2rem;">{esc(row['title'])}</div>
                  <div style="font-size:0.82rem;color:#252824;margin-top:0.45rem;">
                    <strong>{esc(fmt_date(row['start_date']))}</strong> to <strong>{esc(fmt_date(row['end_date']))}</strong>
                    &nbsp;&middot;&nbsp; {row['travelers']} traveller{'s' if row['travelers']>1 else ''}
                    &nbsp;&middot;&nbsp; Budget <strong>{esc(money(row['user_budget_usd']))}</strong>
                    (est. {esc(money(row['estimated_total_usd']))})
                  </div>
                </div>
                """)
        with c_act1:
            st.write("")
            if st.button("Open", key=f"load_{row['plan_id']}", type="primary", width="stretch"):
                loaded = storage.get_trip(row["plan_id"])
                if loaded:
                    st.session_state["current_plan"] = loaded
                    st.rerun()
        with c_act2:
            st.write("")
            loaded_for_pdf = storage.get_trip(row["plan_id"])
            if loaded_for_pdf:
                st.download_button(
                    "PDF",
                    data=generate_itinerary_pdf(
                        loaded_for_pdf,
                        currency=active_currency(),
                        fx_snapshot=get_exchange_rates(),
                        date_format=active_date_format(),
                    ),
                    file_name=f"roamwise-{row['plan_id']}.pdf",
                    mime="application/pdf",
                    key=f"pdf_{row['plan_id']}",
                    width="stretch",
                )
        with c_act3:
            st.write("")
            if st.button("Delete", key=f"del_{row['plan_id']}", width="stretch"):
                storage.delete_trip(row["plan_id"])
                if st.session_state.get("current_plan") and st.session_state["current_plan"].plan_id == row["plan_id"]:
                    st.session_state["current_plan"] = None
                st.toast("Trip deleted.")
                st.rerun()
            if st.button("Edit", key=f"edit_{row['plan_id']}", type="secondary", width="stretch"):
                st.session_state["prefill_destination"] = row["destination"]
                st.session_state["prefill_budget"] = int(row["user_budget_usd"])
                go_to("Plan a Trip")
        render_html("</div>")


def page_itinerary(storage: TripStorage) -> None:
    plan: TravelPlanResult | None = st.session_state.get("current_plan")
    if not plan:
        render_page_header(
            "My itineraries",
            "Open a saved travel plan below or create a new itinerary.",
        )
        if st.button("Plan a new trip", type="primary"):
            go_to("Plan a Trip")
        render_html("<div style='height:0.6rem;'></div>")
        _render_saved_library_section(storage, compact_header=True)
        return

    if st.session_state.get("saved_banner"):
        st.success(st.session_state["saved_banner"])
        st.session_state["saved_banner"] = ""

    # Editorial destination photo banner
    photo_uri = get_destination_photo(plan.request.destination)
    mode_lbl = "Live AI plan" if plan.mode == "live_adk" else "Demo mode sample"
    render_html(f"""
        <div class="rw-itin-banner">
          <img src="{photo_uri}" alt="{esc(plan.request.destination)}" />
          <div class="rw-itin-overlay">
            <div style="margin-bottom:0.4rem;">
              <span style="display:inline-block;background:rgba(255,255,255,0.92);color:#252824;font-size:0.74rem;font-weight:600;padding:0.18rem 0.6rem;border-radius:6px;">
                {esc(mode_lbl)} &middot; {esc(plan.request.origin)} to {esc(plan.request.destination)}
              </span>
            </div>
            <h1 class="rw-itin-title">{esc(plan.title)}</h1>
            <p class="rw-itin-sub">{esc(plan.tagline)}</p>
          </div>
        </div>
        """)

    # Action bar
    ac1, ac2, ac3, ac4 = st.columns([0.95, 1.25, 1.4, 1.4])
    with ac1:
        if st.button("Save trip", type="primary", width="stretch"):
            storage.save_trip(plan)
            st.toast("Saved to My Itineraries.")
    with ac2:
        pdf_bytes = generate_itinerary_pdf(
            plan,
            currency=active_currency(),
            fx_snapshot=get_exchange_rates(),
            date_format=active_date_format(),
        )
        st.download_button(
            "Download PDF",
            data=pdf_bytes,
            file_name=f"roamwise-{plan.plan_id}.pdf",
            mime="application/pdf",
            width="stretch",
        )
    with ac3:
        if st.button("Budget overview", type="secondary", width="stretch"):
            go_to("Budget Overview")
    with ac4:
        if st.button("Planning activity", type="secondary", width="stretch"):
            go_to("AI Planning Activity")

    if plan.mode != "live_adk":
        render_html('<div class="rw-notice"><strong>Demo mode notice:</strong> Generated offline using curated destination data and deterministic budget formulas. Prices are indicative estimates, never confirmed booking quotes.</div>')

    # Clean horizontal summary strip
    render_html(f"""
        <div class="rw-stat-strip">
          <div class="rw-stat-cell">
            <div class="rw-stat-label">Estimated total</div>
            <div class="rw-stat-value">{esc(money(plan.budget_breakdown.total_estimated_usd))}</div>
            <div class="rw-stat-hint">of {esc(money(plan.request.total_budget_usd))} budget</div>
          </div>
          <div class="rw-stat-cell">
            <div class="rw-stat-label">Trip length</div>
            <div class="rw-stat-value">{plan.request.duration_days} days</div>
            <div class="rw-stat-hint">{esc(fmt_date(plan.request.start_date))} to {esc(fmt_date(plan.request.end_date))}</div>
          </div>
          <div class="rw-stat-cell">
            <div class="rw-stat-label">Travellers</div>
            <div class="rw-stat-value">{plan.request.travelers}</div>
            <div class="rw-stat-hint">{esc(plan.request.accommodation_pref)}</div>
          </div>
          <div class="rw-stat-cell">
            <div class="rw-stat-label">Sustainability</div>
            <div class="rw-stat-value">{plan.sustainability_plan.eco_score}/100</div>
            <div class="rw-stat-hint">Review score {plan.review_report.overall_score}/100</div>
          </div>
        </div>
        """)

    render_html(f'<div class="rw-card" style="font-size:0.93rem;line-height:1.58;">{esc(plan.overview)}</div>')

    tab_days, tab_map, tab_food, tab_eco, tab_review, tab_library = st.tabs([
        "Daily schedule",
        "Map",
        "Food & hidden gems",
        "Sustainability",
        "Review & tips",
        "Saved library",
    ])

    with tab_days:
        for day in plan.days:
            with st.expander(
                f"Day {day.day_number} · {fmt_date(day.date_str)} — {day.theme}  ({money(day.daily_estimated_cost_usd)} est. · {day.walking_distance_km:.1f} km walk)",
                expanded=(day.day_number <= 2),
            ):
                st.caption(f"Neighborhood focus: {day.neighborhood_focus}")
                for idx, b in enumerate(day.blocks):
                    slot_l = b.slot.lower()
                    dot_cls = (
                        "rw-tl-dot rw-tl-dot-afternoon" if "after" in slot_l
                        else ("rw-tl-dot rw-tl-dot-evening" if "even" in slot_l else "rw-tl-dot")
                    )
                    show_line = idx < len(day.blocks) - 1
                    line_html = '<div class="rw-tl-line"></div>' if show_line else ""
                    dining_html = (
                        f"<span><strong>Dining:</strong> {esc(b.dining_suggestion)}</span>"
                        if b.dining_suggestion
                        else ""
                    )
                    eco_html = f"<span><strong>Sustainability:</strong> {esc(b.eco_tip)}</span>" if b.eco_tip else ""
                    render_html(f"""
                        <div class="rw-timeline-item">
                          <div class="rw-tl-time">
                            <div class="rw-tl-slot">{esc(b.slot)}</div>
                            <div class="rw-tl-range">{esc(b.time_range)}</div>
                          </div>
                          <div class="rw-tl-axis">
                            <div class="{dot_cls}"></div>
                            {line_html}
                          </div>
                          <div class="rw-tl-content">
                            <div class="rw-tl-head">
                              <div class="rw-tl-title">{esc(b.title)}</div>
                              <div class="rw-tl-cost">Est. ~{esc(money(b.estimated_cost_usd))}</div>
                            </div>
                            <div class="rw-tl-desc">{esc(b.description)}</div>
                            <div class="rw-tl-meta">
                              <span><strong>Location:</strong> {esc(b.location)}</span>
                              <span><strong>Getting there:</strong> {esc(b.transit_tip)}</span>
                              {dining_html}
                              {eco_html}
                            </div>
                          </div>
                        </div>
                        """)

    with tab_map:
        st.caption("Clustered route pins from destination research. Dashed line indicates approximate sequence.")
        _render_folium_map(plan)
        if plan.map_locations:
            df_pins = pd.DataFrame([p.model_dump() for p in plan.map_locations])[["name", "category", "day", "description"]]
            st.dataframe(df_pins, width="stretch", hide_index=True)

    with tab_food:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            st.markdown("#### Recommended dining")
            if plan.activities_food.dining:
                for d in plan.activities_food.dining:
                    render_html(f"""
                        <div class="rw-card" style="padding:0.9rem 1.05rem;margin-bottom:0.6rem;">
                          <div style="display:flex;justify-content:space-between;align-items:baseline;gap:0.4rem;">
                            <strong>{esc(d.name)}</strong>
                            <span class="rw-tag">{esc(d.price_tier)} &middot; ~{esc(money(d.estimated_cost_per_person_usd))}/person</span>
                          </div>
                          <div style="font-size:0.81rem;color:#777C76;margin:0.15rem 0 0.35rem 0;">{esc(d.cuisine)} &middot; {esc(d.meal_type)}</div>
                          <div style="font-size:0.86rem;">Signature: {esc(d.signature_dish)}</div>
                          <div style="font-size:0.79rem;color:#285C45;margin-top:0.2rem;">{esc(d.dietary_note)}</div>
                        </div>
                        """)
            if plan.activities_food.must_try_dishes:
                st.markdown("**Must-try dishes:** " + ", ".join(plan.activities_food.must_try_dishes))

        with col_f2:
            st.markdown("#### Lesser-known places")
            for g in plan.destination_research.hidden_gems:
                render_html(f"""
                    <div class="rw-card" style="padding:0.9rem 1.05rem;margin-bottom:0.6rem;">
                      <div style="display:flex;justify-content:space-between;align-items:baseline;gap:0.4rem;">
                        <strong>{esc(g.name)}</strong>
                        <span class="rw-tag rw-tag-sage">Crowd: {esc(g.crowd_level)}</span>
                      </div>
                      <div style="font-size:0.86rem;margin-top:0.3rem;line-height:1.45;">{esc(g.why_visit)}</div>
                      <div style="font-size:0.79rem;color:#777C76;margin-top:0.25rem;">Recommended time: {esc(g.best_time)}</div>
                    </div>
                    """)
            st.markdown("#### Seasonality")
            render_html(f'<div class="rw-card-subtle" style="font-size:0.86rem;">{esc(plan.destination_research.season_and_weather_note)}</div>')

    with tab_eco:
        render_html(f"""
            <div class="rw-card">
              <div style="font-weight:600;margin-bottom:0.25rem;">Sustainability score: {plan.sustainability_plan.eco_score}/100</div>
              <div style="font-size:0.9rem;color:#252824;line-height:1.5;">{esc(plan.sustainability_plan.carbon_saving_note)}</div>
            </div>
            """)
        e1, e2 = st.columns(2)
        with e1:
            st.markdown("#### Low-carbon transit")
            for t in plan.sustainability_plan.transit_recommendations:
                st.markdown(f"- {t}")
            st.markdown("#### Walkable areas")
            for z in plan.sustainability_plan.walkable_zones:
                st.markdown(f"- {z}")
        with e2:
            st.markdown("#### Less-crowded alternatives")
            for a in plan.sustainability_plan.less_crowded_alternatives:
                st.markdown(f"- {a}")
            st.markdown("#### Responsible travel tips")
            for tip in plan.sustainability_plan.responsible_travel_tips:
                st.markdown(f"- {tip}")

    with tab_review:
        rr = plan.review_report
        render_html(f"""
            <div class="rw-card">
              <div style="display:flex;flex-wrap:wrap;gap:0.5rem 1.25rem;font-size:0.88rem;margin-bottom:0.45rem;">
                <span><strong>Review score:</strong> {rr.overall_score}/100</span>
                <span><strong>Budget consistent:</strong> {'Yes' if rr.budget_consistent else 'Needs adjustment'}</span>
                <span><strong>Schedule conflicts:</strong> {rr.schedule_conflicts_found}</span>
                <span><strong>Distance feasible:</strong> {'Yes' if rr.distance_feasible else 'Check'}</span>
              </div>
              <div style="font-size:0.9rem;color:#777C76;">{esc(rr.summary)}</div>
            </div>
            """)
        if rr.applied_improvements:
            st.markdown("#### Refinements applied")
            for imp in rr.applied_improvements:
                st.markdown(f"- {imp}")
        if rr.issues:
            st.markdown("#### Review notes")
            for iss in rr.issues:
                tag_cls = "rw-tag-terra" if iss.severity == "Warning" else "rw-tag-sage"
                render_html(f"""
                    <div class="rw-card" style="padding:0.75rem 1rem;margin-bottom:0.45rem;">
                      <span class="rw-tag {tag_cls}">{esc(iss.severity)} &middot; {esc(iss.category)}</span>
                      <span style="font-size:0.88rem;margin-left:0.45rem;">{esc(iss.description)}</span>
                      <div style="font-size:0.81rem;color:#777C76;margin-top:0.25rem;">Recommendation: {esc(iss.recommendation)}</div>
                    </div>
                    """)
        if not is_domestic_india(plan.request.destination) and st.session_state.get("pref_country", "India") == "India":
            visa = get_visa_guidance_for_india(plan.request.destination)
            st.markdown("#### Passport & visa note (India travellers)")
            st.info(f"{visa['summary']} Official source: [{visa['label']}]({visa['official_url']})")

        q1, q2 = st.columns(2)
        with q1:
            st.markdown("#### Practical travel tips")
            for tip in plan.travel_tips:
                st.markdown(f"- {tip}")
        with q2:
            st.markdown("#### Packing highlights")
            for p in plan.packing_highlights:
                st.markdown(f"- {p}")

    with tab_library:
        _render_saved_library_section(storage, compact_header=True)


# -------------------------------------------------------------------------
# PAGE 5: Budget Overview
# -------------------------------------------------------------------------
def page_budget() -> None:
    render_page_header(
        "Budget overview",
        "Structured cost breakdown across accommodation, transport, food, activities, and contingency buffer.",
    )

    plan: TravelPlanResult | None = st.session_state.get("current_plan")
    if not plan:
        st.info("Generate or open an itinerary to inspect its estimated budget breakdown.")
        if st.button("Plan a new trip", type="primary"):
            go_to("Plan a Trip")
        return

    bb = plan.budget_breakdown
    cur = active_currency()
    fx_snap = get_exchange_rates()
    cur_meta = SUPPORTED_CURRENCIES[cur]
    sym = cur_meta["symbol"]
    rate = fx_snap.rate_for(cur)

    render_html(f'<div class="rw-notice">{esc(fx_snap.disclaimer(cur))}</div>')
    if not bb.within_budget:
        st.warning(
            f"Estimated total exceeds your target budget by ~{money(abs(bb.remaining_or_over_usd))}. "
            "Review the saving suggestions below or adjust accommodation/duration in Plan a Trip."
        )
    elif bb.utilization_pct >= 92:
        st.info(
            f"Tight margin: estimated spend uses {bb.utilization_pct:.1f}% of your budget ceiling. "
            "Consider keeping a small buffer for local taxes or tips."
        )

    counters_html = build_budget_counters_html(
        total_estimated=convert_from_usd(bb.total_estimated_usd, cur, fx_snap),
        user_budget=convert_from_usd(bb.user_budget_usd, cur, fx_snap),
        remaining_or_over=convert_from_usd(bb.remaining_or_over_usd, cur, fx_snap),
        per_person=convert_from_usd(bb.per_person_total_usd, cur, fx_snap),
        daily_avg=convert_from_usd(bb.daily_estimated_usd, cur, fx_snap),
        utilization_pct=bb.utilization_pct,
        within_budget=bb.within_budget,
        travelers=plan.request.travelers,
        duration_days=plan.request.duration_days,
        currency_symbol=sym,
        locale=cur_meta["locale"],
        formatted_total=money(bb.total_estimated_usd),
        formatted_budget=money(bb.user_budget_usd),
    )
    st.iframe(counters_html, height=225)

    df_cat = pd.DataFrame([
        {
            "category": c.category,
            "estimated_local": round(c.estimated_usd * rate, 2),
            "estimated_label": money(c.estimated_usd),
            "share_pct": c.share_pct,
            "per_person_local": round(c.per_person_usd * rate, 2),
            "per_person_label": money(c.per_person_usd),
            "notes": c.notes,
        }
        for c in bb.categories
    ])
    chart_font = dict(color="#252824", family="Inter, sans-serif", size=12)

    ch1, ch2 = st.columns(2)
    with ch1:
        with st.container(border=True):
            fig_donut = px.pie(
                df_cat,
                names="category",
                values="estimated_local",
                hole=0.58,
                color_discrete_sequence=CHART_PALETTE,
                title=f"Cost allocation ({cur})",
            )
            fig_donut.update_traces(textinfo="percent", textfont_size=11)
            fig_donut.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=chart_font,
                title_font=dict(family="Manrope, Inter, sans-serif", size=15, color="#252824"),
                legend=dict(orientation="h", y=-0.16, font=dict(size=11)),
                margin=dict(t=46, b=40, l=16, r=16),
                height=340,
                transition=dict(duration=500, easing="cubic-in-out"),
            )
            st.plotly_chart(fig_donut, width="stretch")

    with ch2:
        with st.container(border=True):
            sorted_cat = df_cat.sort_values("estimated_local", ascending=True)
            fig_bar = px.bar(
                sorted_cat,
                x="estimated_local",
                y="category",
                orientation="h",
                text="estimated_label",
                color_discrete_sequence=["#234B3A"],
                title=f"Estimated spend by category ({cur})",
            )
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(
                showlegend=False,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=chart_font,
                title_font=dict(family="Manrope, Inter, sans-serif", size=15, color="#252824"),
                xaxis=dict(title="", gridcolor="#E8EAE6", zeroline=False),
                yaxis=dict(title=""),
                margin=dict(t=46, b=24, l=10, r=98),
                height=340,
                transition=dict(duration=500, easing="cubic-in-out"),
            )
            st.plotly_chart(fig_bar, width="stretch")

    ch3, ch4 = st.columns([1.25, 1.0])
    with ch3:
        with st.container(border=True):
            df_days = pd.DataFrame([
                {
                    "Day": f"Day {d.day_number}",
                    "Estimated": round(d.daily_estimated_cost_usd * rate, 2),
                    "Label": money(d.daily_estimated_cost_usd),
                }
                for d in plan.days
            ])
            fig_days = px.bar(
                df_days,
                x="Day",
                y="Estimated",
                text="Label",
                color_discrete_sequence=["#6B8F7C"],
                title=f"Estimated daily on-ground spend ({cur})",
            )
            fig_days.update_traces(textposition="outside")
            fig_days.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=chart_font,
                title_font=dict(family="Manrope, Inter, sans-serif", size=15, color="#252824"),
                xaxis=dict(title=""),
                yaxis=dict(title="", gridcolor="#E8EAE6", zeroline=False),
                margin=dict(t=46, b=24, l=12, r=16),
                height=300,
                transition=dict(duration=500, easing="cubic-in-out"),
            )
            st.plotly_chart(fig_days, width="stretch")

    with ch4:
        with st.container(border=True):
            est_loc = round(bb.total_estimated_usd * rate, 0)
            bud_loc = round(bb.user_budget_usd * rate, 0)
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=est_loc,
                    delta={
                        "reference": bud_loc,
                        "increasing": {"color": "#B96B4B"},
                        "decreasing": {"color": "#234B3A"},
                    },
                    number={"prefix": sym, "valueformat": ",.0f", "font": {"color": "#252820", "family": "Inter, sans-serif", "size": 20}},
                    title={"text": f"Estimated vs. target ({cur})", "font": {"color": "#252820", "family": "Inter, sans-serif", "size": 14}},
                    gauge={
                        "axis": {"range": [0, max(bud_loc * 1.25, est_loc * 1.15)], "tickcolor": "#5E635A"},
                        "bar": {"color": "#234B3A" if bb.within_budget else "#B96B4B"},
                        "bgcolor": "#F1F0E8",
                        "borderwidth": 0,
                        "threshold": {"line": {"color": "#252820", "width": 2.5}, "thickness": 0.78, "value": bud_loc},
                    },
                )
            )
            fig_gauge.update_layout(
                paper_bgcolor="#FFFFFF",
                font=chart_font,
                margin=dict(t=48, b=18, l=28, r=28),
                height=300,
            )
            st.plotly_chart(fig_gauge, width="stretch")

    st.markdown("### Breakdown table")
    display_df = df_cat[["category", "estimated_label", "share_pct", "per_person_label", "notes"]].rename(
        columns={
            "category": "Category",
            "estimated_label": f"Estimated ({cur})",
            "share_pct": "Share (%)",
            "per_person_label": f"Per person ({cur})",
            "notes": "Notes",
        }
    )
    st.dataframe(display_df, width="stretch", hide_index=True)

    st.markdown("### Cost-saving suggestions")
    import re as _re
    for s in bb.saving_suggestions:
        localized = _re.sub(
            r"\$([\d,]+(?:\.\d+)?)",
            lambda m: money(float(m.group(1).replace(",", ""))),
            s,
        )
        st.markdown(f"- {localized}")


# -------------------------------------------------------------------------
# PAGE: Settings
# -------------------------------------------------------------------------
def page_settings(storage: TripStorage, config) -> None:
    render_page_header(
        "Settings",
        "Manage your Gemini API configuration, execution mode, and local trip storage.",
    )

    with st.container(border=True):
        st.markdown("#### AI engine configuration")
        key_input = st.text_input(
            "Gemini API key",
            value=st.session_state["api_key_override"],
            type="password",
            help="Stored only in the current browser session. For persistence, set GOOGLE_API_KEY in your .env file.",
            placeholder="AIza...",
            key="settings_api_key",
        )
        if key_input != st.session_state["api_key_override"]:
            st.session_state["api_key_override"] = key_input
            st.rerun()

        cfg = get_config(api_key_override=key_input if key_input.strip() else None)
        if cfg.has_valid_api_key:
            toggle_demo = st.toggle(
                "Run in offline Demo Mode instead of calling Gemini",
                value=st.session_state["force_demo"],
                key="settings_demo_toggle",
            )
            st.session_state["force_demo"] = toggle_demo
            st.caption(f"Configured model: `{cfg.model_name}` · Vertex AI: `{cfg.use_vertex_ai}`")
        else:
            render_html('<div class="rw-notice">No Gemini API key detected in this session or <code>.env</code>. The app is running in offline Demo Mode.</div>')

    with st.container(border=True):
        st.markdown("#### Regional & currency preferences")
        r1, r2, r3 = st.columns(3)
        cur_codes = list(SUPPORTED_CURRENCIES.keys())
        with r1:
            sel_cur = st.selectbox(
                "Display currency",
                cur_codes,
                index=cur_codes.index(active_currency()),
                format_func=lambda c: SUPPORTED_CURRENCIES[c]["name"],
                key="settings_currency",
            )
            st.session_state["pref_currency"] = sel_cur
        with r2:
            sel_country = st.selectbox(
                "Home country",
                ["India", "United States", "United Kingdom", "European Union", "Japan", "Singapore", "Other"],
                index=["India", "United States", "United Kingdom", "European Union", "Japan", "Singapore", "Other"].index(
                    st.session_state.get("pref_country", "India")
                ) if st.session_state.get("pref_country", "India") in ["India", "United States", "United Kingdom", "European Union", "Japan", "Singapore", "Other"] else 0,
                key="settings_country",
            )
            st.session_state["pref_country"] = sel_country
        with r3:
            sel_dfmt = st.selectbox(
                "Date format",
                ["DD-MM-YYYY", "YYYY-MM-DD"],
                index=0 if active_date_format() == "DD-MM-YYYY" else 1,
                key="settings_date_fmt",
            )
            st.session_state["pref_date_format"] = sel_dfmt

        fx_info = get_exchange_rates()
        st.caption(
            f"Locale: `en-IN` · Timezone: `{st.session_state.get('pref_timezone', 'Asia/Kolkata')}` · "
            f"Units: Metric (`km`, `°C`, `kg`) · Time: `12-hour` · Phone default: `+91`"
        )
        st.caption(fx_info.disclaimer(sel_cur))

    with st.container(border=True):
        st.markdown("#### Application preferences")
        p1, p2 = st.columns(2)
        with p1:
            def_style = st.selectbox(
                "Default travel style",
                TRAVEL_STYLES,
                index=TRAVEL_STYLES.index(st.session_state.get("pref_default_style", "Balanced"))
                if st.session_state.get("pref_default_style", "Balanced") in TRAVEL_STYLES
                else 0,
                key="settings_def_style",
            )
            st.session_state["pref_default_style"] = def_style
        with p2:
            st.write("")
            st.write("")
            pref_auto = st.toggle(
                "Auto-save generated trips to SQLite",
                value=bool(st.session_state.get("pref_auto_save", True)),
                key="settings_auto_save",
            )
            st.session_state["pref_auto_save"] = pref_auto

    with st.container(border=True):
        st.markdown("#### Local storage")
        st.write(f"SQLite database location: `{config.db_path}`")
        st.write(f"Saved itineraries: **{storage.count_trips()}**")

    with st.container(border=True):
        st.markdown("#### Data & pricing transparency")
        st.write(
            "RoamWise AI does not fabricate live flight availability, hotel inventory, or confirmed booking prices. "
            "All monetary figures are planning estimates intended to help structure your budget before booking directly with providers."
        )


def main() -> None:
    st.set_page_config(
        page_title="RoamWise — Intelligent Travel Planning",
        page_icon=str(FAVICON_PATH) if FAVICON_PATH.exists() else "R",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    load_styles()
    init_state()

    initial_cfg = get_config(
        api_key_override=st.session_state["api_key_override"] if st.session_state["api_key_override"].strip() else None
    )
    storage = TripStorage(initial_cfg.db_path)
    config = render_sidebar(storage)

    page = st.session_state["nav_page"]
    if page == "Home":
        page_home(storage, config)
    elif page == "Plan a Trip":
        page_plan_trip(storage, config)
    elif page == "My Itineraries":
        page_itinerary(storage)
    elif page == "Explore Destinations":
        page_explore()
    elif page == "Budget Overview":
        page_budget()
    elif page == "AI Planning Activity":
        page_process()
    elif page == "Settings":
        page_settings(storage, config)


if __name__ == "__main__":
    main()
