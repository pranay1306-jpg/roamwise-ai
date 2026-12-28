"""India-first currency conversion, Indian number formatting, and regional defaults.

Design principle:
- Internal trip math and SQLite columns store base values in USD for strict
  backward compatibility with existing saved trips (no historic numeric data is
  ever misread as INR).
- Display, inputs, charts, PDFs, and AI guidance convert accurately into the
  user's preferred currency (default: INR ₹).
- Exchange rates come from the free, keyless Frankfurter (ECB) API with caching
  and an explicit offline fallback table (never presented as live verified quotes).
"""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from typing import Any

SUPPORTED_CURRENCIES: dict[str, dict[str, str]] = {
    "INR": {"symbol": "₹", "pdf_code": "INR ", "name": "Indian Rupee (INR)", "locale": "en-IN"},
    "USD": {"symbol": "$", "pdf_code": "$", "name": "US Dollar (USD)", "locale": "en-US"},
    "EUR": {"symbol": "€", "pdf_code": "EUR ", "name": "Euro (EUR)", "locale": "en-IE"},
    "GBP": {"symbol": "£", "pdf_code": "GBP ", "name": "British Pound (GBP)", "locale": "en-GB"},
    "JPY": {"symbol": "¥", "pdf_code": "JPY ", "name": "Japanese Yen (JPY)", "locale": "ja-JP"},
    "SGD": {"symbol": "S$", "pdf_code": "SGD ", "name": "Singapore Dollar (SGD)", "locale": "en-SG"},
}

# Offline reference fallback rates (1 USD -> target). Clearly labeled when used.
FALLBACK_USD_RATES: dict[str, float] = {
    "USD": 1.0,
    "INR": 84.50,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 154.0,
    "SGD": 1.34,
}
FALLBACK_DATE = "offline reference"

INDIA_DEFAULTS: dict[str, str] = {
    "locale": "en-IN",
    "timezone": "Asia/Kolkata",
    "date_format": "DD-MM-YYYY",
    "country": "India",
    "currency": "INR",
    "phone_code": "+91",
    "distance_unit": "km",
    "temperature_unit": "°C",
    "weight_unit": "kg",
    "time_format": "12-hour",
}

INDIAN_ORIGIN_CITIES: list[str] = [
    "Bengaluru, India",
    "Chennai, India",
    "Hyderabad, India",
    "Mumbai, India",
    "New Delhi, India",
    "Kolkata, India",
    "Kochi, India",
    "Pune, India",
]

# Simple process-level FX cache (6-hour TTL)
_FX_CACHE: dict[str, Any] = {"ts": 0.0, "snapshot": None}
_CACHE_TTL_SECONDS = 6 * 3600


@dataclass(frozen=True)
class ExchangeRateSnapshot:
    """Metadata-rich snapshot of USD -> target exchange rates."""

    rates: dict[str, float]
    as_of_date: str
    source: str
    is_fallback: bool

    def rate_for(self, currency: str) -> float:
        code = (currency or "INR").upper()
        return float(self.rates.get(code, FALLBACK_USD_RATES.get(code, 1.0)))

    def disclaimer(self, currency: str = "INR") -> str:
        code = (currency or "INR").upper()
        if code == "USD":
            return "Displayed in base currency USD. All travel costs are indicative estimates."
        r = self.rate_for(code)
        if self.is_fallback:
            return (
                f"Converted at offline reference rate (1 USD ≈ {r:.2f} {code}; live FX unavailable). "
                "Verify current rates before booking. All prices are estimates."
            )
        return (
            f"Converted using {self.source} rate as of {self.as_of_date} "
            f"(1 USD ≈ {r:.2f} {code}). All travel costs are indicative estimates, not confirmed quotes."
        )


def get_exchange_rates(force_refresh: bool = False, timeout_s: float = 4.0) -> ExchangeRateSnapshot:
    """Fetch cached live USD exchange rates from Frankfurter (ECB), with honest offline fallback."""
    now = time.time()
    cached = _FX_CACHE.get("snapshot")
    if not force_refresh and cached is not None and (now - _FX_CACHE.get("ts", 0.0)) < _CACHE_TTL_SECONDS:
        return cached

    try:
        targets = ",".join(c for c in SUPPORTED_CURRENCIES if c != "USD")
        url = f"https://api.frankfurter.app/latest?from=USD&to={targets}"
        req = urllib.request.Request(url, headers={"User-Agent": "RoamWiseAI/1.0"})
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        raw_rates = payload.get("rates") or {}
        merged = dict(FALLBACK_USD_RATES)
        for code, val in raw_rates.items():
            if code in SUPPORTED_CURRENCIES and float(val) > 0:
                merged[code] = float(val)
        merged["USD"] = 1.0
        snap = ExchangeRateSnapshot(
            rates=merged,
            as_of_date=str(payload.get("date") or datetime.now().strftime("%d-%m-%Y")),
            source="ECB / Frankfurter",
            is_fallback=False,
        )
    except Exception:
        snap = ExchangeRateSnapshot(
            rates=dict(FALLBACK_USD_RATES),
            as_of_date=FALLBACK_DATE,
            source="Offline fallback reference",
            is_fallback=True,
        )

    _FX_CACHE["ts"] = now
    _FX_CACHE["snapshot"] = snap
    return snap


def format_indian_number(value: float, decimals: int = 0) -> str:
    """Format a number using the Indian grouping system: 1,000 / 25,000 / 1,50,000 / 12,50,000."""
    neg = value < 0
    num = abs(float(value))
    if decimals > 0:
        s = f"{num:.{decimals}f}"
        int_part, frac_part = s.split(".")
    else:
        int_part, frac_part = f"{round(num):.0f}", ""

    if len(int_part) > 3:
        last3 = int_part[-3:]
        rest = int_part[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        formatted = ",".join(groups) + "," + last3
    else:
        formatted = int_part

    if frac_part:
        formatted = f"{formatted}.{frac_part}"
    return f"-{formatted}" if neg else formatted


def format_inr_compact(amount_inr: float) -> str:
    """Return Indian lakh / crore shorthand for large amounts."""
    val = abs(float(amount_inr))
    sign = "-" if amount_inr < 0 else ""
    if val >= 10_000_000:
        return f"{sign}₹{val / 10_000_000:.2f} Cr"
    if val >= 100_000:
        return f"{sign}₹{val / 100_000:.2f} L"
    return f"{sign}₹{format_indian_number(val)}"


def convert_from_usd(amount_usd: float, currency: str = "INR", snapshot: ExchangeRateSnapshot | None = None) -> float:
    """Convert an internal USD figure into the requested display currency."""
    snap = snapshot or get_exchange_rates()
    return float(amount_usd) * snap.rate_for(currency)


def convert_to_usd(amount: float, currency: str = "INR", snapshot: ExchangeRateSnapshot | None = None) -> float:
    """Convert a user-entered currency figure into internal base USD."""
    snap = snapshot or get_exchange_rates()
    rate = snap.rate_for(currency)
    return float(amount) / (rate if rate > 0 else 1.0)


def format_money(
    amount_usd: float,
    currency: str = "INR",
    snapshot: ExchangeRateSnapshot | None = None,
    decimals: int = 0,
    for_pdf: bool = False,
) -> str:
    """Convert a USD amount and format cleanly in the target currency (Indian grouping for INR)."""
    code = (currency or "INR").upper()
    meta = SUPPORTED_CURRENCIES.get(code, SUPPORTED_CURRENCIES["INR"])
    val = convert_from_usd(amount_usd, code, snapshot=snapshot)
    prefix = meta["pdf_code"] if for_pdf else meta["symbol"]
    if code == "INR":
        body = format_indian_number(val, decimals=decimals)
    elif code == "JPY":
        body = f"{round(val):,}"
    else:
        body = f"{val:,.{decimals}f}"
    if body.startswith("-"):
        return f"-{prefix}{body[1:]}"
    return f"{prefix}{body}"


def format_date_in(iso_or_date: Any, date_format: str = "DD-MM-YYYY") -> str:
    """Format an ISO date string or date object using DD-MM-YYYY (India default) or YYYY-MM-DD."""
    if not iso_or_date:
        return ""
    if hasattr(iso_or_date, "strftime"):
        return iso_or_date.strftime("%d-%m-%Y" if date_format == "DD-MM-YYYY" else "%Y-%m-%d")
    s = str(iso_or_date).strip()[:10]
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
        return dt.strftime("%d-%m-%Y" if date_format == "DD-MM-YYYY" else "%Y-%m-%d")
    except Exception:
        return s


def is_domestic_india(destination: str) -> bool:
    """Heuristic check for domestic Indian destinations vs. international trips."""
    dl = (destination or "").lower()
    hints = (
        "india", "jaipur", "goa", "kerala", "kochi", "munnar", "udaipur",
        "varanasi", "ladakh", "leh", "rishikesh", "shimla", "manali",
        "mysuru", "mysore", "hampi", "darjeeling", "sikkim", "andaman",
        "bengaluru", "chennai", "hyderabad", "mumbai", "delhi", "kolkata",
        "pune", "agartala", "pondicherry", "puducherry", "coorg", "ooty",
    )
    return any(h in dl for h in hints)
