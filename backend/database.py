"""SQLite persistence layer for JARVIS ROOM (UTR orders, whiteboard state, visitor analytics)."""

from __future__ import annotations

import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

DEFAULT_DB_PATH = os.getenv("JARVIS_DB_PATH", os.path.join(os.path.dirname(__file__), "jarvis_room.db"))


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_connection(db_path: str | None = None) -> Iterator[sqlite3.Connection]:
    path = db_path or DEFAULT_DB_PATH
    conn = sqlite3.connect(path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS utr_transactions (
                id TEXT PRIMARY KEY,
                utr TEXT UNIQUE NOT NULL,
                product TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                upi_id TEXT NOT NULL,
                visitor_name TEXT,
                client_ip TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS whiteboard_state (
                board_id TEXT PRIMARY KEY,
                image_data_url TEXT NOT NULL,
                updated_by TEXT,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS visitor_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                room TEXT,
                detail TEXT,
                client_ip TEXT,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_events_type ON visitor_events(event_type);
            """
        )


def record_utr_transaction(
    utr: str,
    product: str,
    amount_inr: int,
    upi_id: str,
    visitor_name: str = "",
    client_ip: str = "",
    db_path: str | None = None,
) -> tuple[bool, dict[str, Any]]:
    order_id = f"JRV-{uuid.uuid4().hex[:10].upper()}"
    now = utc_now_iso()
    try:
        with get_connection(db_path) as conn:
            conn.execute(
                """
                INSERT INTO utr_transactions (id, utr, product, amount_inr, upi_id, visitor_name, client_ip, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (order_id, utr, product, amount_inr, upi_id, visitor_name[:64], client_ip[:64], now),
            )
        return True, {
            "order_id": order_id,
            "utr": utr,
            "product": product,
            "amount_inr": amount_inr,
            "upi_id": upi_id,
            "visitor_name": visitor_name[:64],
            "created_at": now,
        }
    except sqlite3.IntegrityError:
        with get_connection(db_path) as conn:
            row = conn.execute(
                "SELECT id, created_at FROM utr_transactions WHERE utr = ?",
                (utr,),
            ).fetchone()
        return False, {
            "order_id": row["id"] if row else None,
            "utr": utr,
            "created_at": row["created_at"] if row else None,
        }


def save_whiteboard(
    image_data_url: str,
    updated_by: str = "visitor",
    board_id: str = "main",
    db_path: str | None = None,
) -> dict[str, Any]:
    now = utc_now_iso()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO whiteboard_state (board_id, image_data_url, updated_by, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(board_id) DO UPDATE SET
                image_data_url = excluded.image_data_url,
                updated_by = excluded.updated_by,
                updated_at = excluded.updated_at
            """,
            (board_id, image_data_url, updated_by[:64], now),
        )
    return {"board_id": board_id, "updated_by": updated_by[:64], "updated_at": now}


def get_whiteboard(board_id: str = "main", db_path: str | None = None) -> dict[str, Any] | None:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT board_id, image_data_url, updated_by, updated_at FROM whiteboard_state WHERE board_id = ?",
            (board_id,),
        ).fetchone()
    return dict(row) if row else None


def log_visitor_event(
    event_type: str,
    room: str = "",
    detail: str = "",
    client_ip: str = "",
    db_path: str | None = None,
) -> dict[str, Any]:
    now = utc_now_iso()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO visitor_events (event_type, room, detail, client_ip, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (event_type[:64], room[:64], detail[:256], client_ip[:64], now),
        )
    return {"event_type": event_type[:64], "room": room[:64], "created_at": now}


def get_analytics_summary(db_path: str | None = None) -> dict[str, Any]:
    with get_connection(db_path) as conn:
        total_orders = conn.execute("SELECT COUNT(*) FROM utr_transactions").fetchone()[0]
        total_revenue = conn.execute("SELECT COALESCE(SUM(amount_inr), 0) FROM utr_transactions").fetchone()[0]
        total_events = conn.execute("SELECT COUNT(*) FROM visitor_events").fetchone()[0]
        by_type = {
            row["event_type"]: row["cnt"]
            for row in conn.execute(
                "SELECT event_type, COUNT(*) AS cnt FROM visitor_events GROUP BY event_type"
            ).fetchall()
        }
    return {
        "total_orders": total_orders,
        "total_revenue_inr": total_revenue,
        "total_events": total_events,
        "events_by_type": by_type,
    }
