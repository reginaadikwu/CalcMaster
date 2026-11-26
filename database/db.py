
"""Database connection and initialization management for CalcMaster."""

import sqlite3
from pathlib import Path

from config import Config


SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def get_connection():
    """Create and return a connection to the CalcMaster database."""
    database_path = Path(Config.DATABASE_PATH)

    if str(database_path) != ":memory:":
        database_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        connection = sqlite3.connect(
            str(database_path),
            timeout=10,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    except sqlite3.Error as exc:
        raise RuntimeError(
            f"Could not connect to the database: {exc}"
        ) from exc


def initialize_database():
    """Create database tables and indexes from the schema file."""
    if not SCHEMA_PATH.is_file():
        raise FileNotFoundError(
            f"Database schema not found: {SCHEMA_PATH}"
        )

    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        with get_connection() as connection:
            connection.executescript(schema)

    except (sqlite3.Error, OSError) as exc:
        raise RuntimeError(
            f"Could not initialize the database: {exc}"
        ) from exc
