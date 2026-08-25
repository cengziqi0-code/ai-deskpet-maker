from __future__ import annotations

import sqlite3
from datetime import datetime

from deskpet import paths


def connect() -> sqlite3.Connection:
    path = paths.db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                species TEXT NOT NULL,
                prompt TEXT NOT NULL DEFAULT '',
                spec_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")
