"""Database connection, schema setup, and query helpers for StudyShare."""

import os
import sqlite3
from flask import current_app, g


SUBJECTS = [
    "Computer Science",
    "Mathematics",
    "Open Source",
    "Databases",
    "Machine Learning",
]

MATERIAL_TYPES = [
    "Lecture Notes",
    "Cheat Sheet",
    "Exam Guide",
]

TASK_STATUSES = [
    "To Do",
    "In Progress",
    "Done",
]

REPORT_REASONS = [
    ("spam", "Spam or misleading link"),
    ("harmful content", "Harmful, hateful, or unsafe content (Code of Conduct)"),
    ("copyright/plagiarism", "Copyright infringement or uncredited plagiarism"),
]


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS materials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    subject TEXT NOT NULL,
    material_type TEXT NOT NULL DEFAULT 'Lecture Notes',
    author TEXT NOT NULL,
    description TEXT NOT NULL,
    content TEXT NOT NULL,
    resource_url TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M', 'now'))
);

CREATE TABLE IF NOT EXISTS ratings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    score INTEGER NOT NULL CHECK (score >= 1 AND score <= 5),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M', 'now')),
    FOREIGN KEY (material_id) REFERENCES materials (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    author TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M', 'now')),
    FOREIGN KEY (material_id) REFERENCES materials (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER,
    material_title TEXT NOT NULL,
    reason TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    reporter TEXT NOT NULL DEFAULT 'Anonymous Student',
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M', 'now')),
    resolved_at TEXT,
    FOREIGN KEY (material_id) REFERENCES materials (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS planner_tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    course_name TEXT NOT NULL,
    deadline TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'To Do',
    material_id INTEGER,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M', 'now')),
    FOREIGN KEY (material_id) REFERENCES materials (id) ON DELETE SET NULL
);
"""


def resolve_sqlite_path(database_url: str, default_path: str) -> str:
    """Convert a DATABASE_URL (e.g. sqlite:///instance/studyshare.db) into a file path."""
    if not database_url:
        return default_path
    url = database_url.strip()
    if url in (":memory:", "sqlite:///:memory:"):
        return ":memory:"
    if url.startswith("sqlite:///"):
        raw_path = url[len("sqlite:///"):]
        return raw_path or default_path
    return url


def get_db() -> sqlite3.Connection:
    """Return a SQLite connection for the current request context."""
    db_path = current_app.config["DATABASE"]
    if db_path == ":memory:":
        if "memory_db" not in current_app.extensions:
            conn = sqlite3.connect(":memory:")
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            current_app.extensions["memory_db"] = conn
        return current_app.extensions["memory_db"]

    if "db" not in g:
        parent_dir = os.path.dirname(os.path.abspath(db_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


def close_db(_error=None) -> None:
    """Close the SQLite connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db_and_seed() -> None:
    """Create database tables and auto-seed demo data when empty."""
    from studyshare.seed import seed_if_empty

    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()
    seed_if_empty(db)
