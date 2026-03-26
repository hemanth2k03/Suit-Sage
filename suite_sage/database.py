from __future__ import annotations

import sqlite3
from pathlib import Path

from suite_sage.config import Settings


def connect(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


def initialize_database(settings: Settings) -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    schema = (settings.root_dir / "suite_sage" / "schema.sql").read_text(encoding="utf-8")

    with connect(settings.db_path) as connection:
        connection.executescript(schema)
        connection.commit()


def reset_database(settings: Settings) -> None:
    if settings.db_path.exists():
        settings.db_path.unlink()
    initialize_database(settings)
