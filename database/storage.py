"""SQLite persistence layer for RoamWise AI saved trips."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from utils.schemas import TravelPlanResult


class TripStorage:
    """Lightweight SQLite CRUD repository for saved TravelPlanResult objects."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_trips (
                    plan_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    origin TEXT NOT NULL,
                    destination TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    duration_days INTEGER NOT NULL,
                    travelers INTEGER NOT NULL,
                    user_budget_usd REAL NOT NULL,
                    estimated_total_usd REAL NOT NULL,
                    eco_score INTEGER NOT NULL,
                    review_score INTEGER NOT NULL,
                    mode TEXT NOT NULL,
                    model_used TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_trip(self, plan: TravelPlanResult) -> None:
        """Insert or replace a saved trip record."""
        payload = plan.model_dump_json()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO saved_trips (
                    plan_id, title, origin, destination, start_date, end_date,
                    duration_days, travelers, user_budget_usd, estimated_total_usd,
                    eco_score, review_score, mode, model_used, created_at, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(plan_id) DO UPDATE SET
                    title = excluded.title,
                    payload_json = excluded.payload_json,
                    estimated_total_usd = excluded.estimated_total_usd,
                    eco_score = excluded.eco_score,
                    review_score = excluded.review_score
                """,
                (
                    plan.plan_id,
                    plan.title,
                    plan.request.origin,
                    plan.request.destination,
                    plan.request.start_date.isoformat(),
                    plan.request.end_date.isoformat(),
                    plan.request.duration_days,
                    plan.request.travelers,
                    plan.request.total_budget_usd,
                    plan.budget_breakdown.total_estimated_usd,
                    plan.sustainability_plan.eco_score,
                    plan.review_report.overall_score,
                    plan.mode,
                    plan.model_used,
                    plan.created_at,
                    payload,
                ),
            )
            conn.commit()

    def list_trips(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return lightweight summary rows for all saved trips, newest first."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT plan_id, title, origin, destination, start_date, end_date,
                       duration_days, travelers, user_budget_usd, estimated_total_usd,
                       eco_score, review_score, mode, model_used, created_at
                FROM saved_trips
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_trip(self, plan_id: str) -> TravelPlanResult | None:
        """Fetch and validate a single saved trip by ID."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM saved_trips WHERE plan_id = ?",
                (plan_id,),
            ).fetchone()
        if not row:
            return None
        data = json.loads(row["payload_json"])
        return TravelPlanResult.model_validate(data)

    def delete_trip(self, plan_id: str) -> bool:
        """Delete a saved trip by ID. Returns True if a row was removed."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM saved_trips WHERE plan_id = ?", (plan_id,))
            conn.commit()
            return cur.rowcount > 0

    def count_trips(self) -> int:
        """Return total number of saved trips."""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM saved_trips").fetchone()
            return int(row["cnt"]) if row else 0
