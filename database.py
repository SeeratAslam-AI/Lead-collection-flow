"""
SafeX Solutions - WhatsApp Auto-Reply Bot
Module: Lead Collection Flow - Database Layer

Handles saving completed leads into a local SQLite database
(leads.db). This uses the same simple SQLite approach as the
group's Week 1 FastAPI/SQLite backend, so it integrates cleanly.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "leads.db"


def init_db():
    """Creates the leads table if it doesn't already exist."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            lead_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            name TEXT,
            contact TEXT,
            interest TEXT,
            status TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_lead(lead: dict):
    """
    Inserts one completed lead into the database.
    Expects keys: user_id, name, contact, interest, status, timestamp
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO leads (user_id, name, contact, interest, status, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        lead.get("user_id"),
        lead.get("name"),
        lead.get("contact"),
        lead.get("interest"),
        lead.get("status", "completed"),
        lead.get("timestamp"),
    ))
    conn.commit()
    conn.close()


def get_all_leads():
    """Returns all stored leads as a list of dicts (useful for dashboard/analytics)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM leads ORDER BY lead_id DESC")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows
