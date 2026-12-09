
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "research.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS research_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                topic TEXT,
                report TEXT,
                created_at TEXT
            )
        """)


def save_research(username, topic, report):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO research_history
            (username, topic, report, created_at)
            VALUES (?, ?, ?, ?)""",
            (username, topic, report, datetime.now().isoformat())
        )


def get_history(username):
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT id, topic, report, created_at
            FROM research_history
            WHERE username = ?
            ORDER BY id DESC""",
            (username,)
        ).fetchall()

    return rows
