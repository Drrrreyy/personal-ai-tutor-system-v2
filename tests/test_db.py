import sqlite3
from pathlib import Path

from scripts.tutor.db import initialize_schema


REQUIRED_TABLES = {
    "subjects",
    "materials",
    "units",
    "lesson_cards",
    "classroom_events",
    "mastery_records",
    "review_queue",
}


def test_initialize_schema_creates_required_tables(tmp_path):
    db_path = tmp_path / "tutor.sqlite"

    initialize_schema(db_path)

    with sqlite3.connect(db_path) as connection:
        table_names = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert REQUIRED_TABLES.issubset(table_names)


def test_mastery_records_include_required_evidence_column(tmp_path):
    db_path = tmp_path / "tutor.sqlite"

    initialize_schema(db_path)

    with sqlite3.connect(db_path) as connection:
        columns = {
            row[1]: row
            for row in connection.execute("PRAGMA table_info(mastery_records)")
        }

    assert "evidence" in columns
    assert columns["evidence"][3] == 1


def test_initialize_schema_does_not_create_project_database(tmp_path):
    initialize_schema(tmp_path / "tutor.sqlite")

    assert not Path("data/tutor.sqlite").exists()
