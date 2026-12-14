from contextlib import closing
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "research.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with closing(get_connection()) as conn:
        with conn:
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
    clean_user = (username or "user").strip() or "user"
    with closing(get_connection()) as conn:
        with conn:
            conn.execute(
                """INSERT INTO research_history
                (username, topic, report, created_at)
                VALUES (?, ?, ?, ?)""",
                (clean_user, topic, report, datetime.now().isoformat())
            )


def get_history(username):
    clean_user = (username or "user").strip() or "user"
    with closing(get_connection()) as conn:
        rows = conn.execute(
            """SELECT id, topic, report, created_at
            FROM research_history
            WHERE username = ?
            ORDER BY id DESC""",
            (clean_user,)
        ).fetchall()

    return rows
