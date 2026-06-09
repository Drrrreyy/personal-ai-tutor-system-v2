import json
import sqlite3

import pytest

from scripts.tutor.db import initialize_schema
from scripts.tutor.events import EventError, record_event, record_mastery_update


def seed_subject_and_unit(db_path):
    with sqlite3.connect(db_path) as connection:
        subject_id = connection.execute(
            "INSERT INTO subjects (name, status) VALUES (?, ?)",
            ("数学一", "active"),
        ).lastrowid
        unit_id = connection.execute(
            """
            INSERT INTO units (subject_id, title, order_index, source_range, trust_level)
            VALUES (?, ?, ?, ?, ?)
            """,
            (subject_id, "函数极限", 1, "fixture heading 函数极限", "parsed"),
        ).lastrowid
    return subject_id, unit_id


def test_record_event_persists_payload_json(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    initialize_schema(db_path)
    subject_id, unit_id = seed_subject_and_unit(db_path)

    event_id = record_event(
        db_path=db_path,
        session_id="session-1",
        subject_id=subject_id,
        unit_id=unit_id,
        event_type="question_asked",
        payload={"question": "极限关注 x=0 的取值吗？"},
    )

    with sqlite3.connect(db_path) as connection:
        row = connection.execute(
            "SELECT event_type, payload_json FROM classroom_events WHERE id = ?",
            (event_id,),
        ).fetchone()

    assert row[0] == "question_asked"
    assert json.loads(row[1]) == {"question": "极限关注 x=0 的取值吗？"}


def test_record_event_rejects_unknown_event_type(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    initialize_schema(db_path)
    subject_id, unit_id = seed_subject_and_unit(db_path)

    with pytest.raises(EventError, match="event_type"):
        record_event(
            db_path=db_path,
            session_id="session-1",
            subject_id=subject_id,
            unit_id=unit_id,
            event_type="made_up",
            payload={},
        )


def test_record_mastery_update_requires_evidence_for_passed_levels(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    initialize_schema(db_path)
    subject_id, unit_id = seed_subject_and_unit(db_path)

    with pytest.raises(EventError, match="evidence"):
        record_mastery_update(
            db_path=db_path,
            session_id="session-1",
            subject_id=subject_id,
            unit_id=unit_id,
            concept="函数极限定义",
            level="passed",
            evidence="",
        )


def test_record_mastery_update_stores_misconception_and_next_action(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    initialize_schema(db_path)
    subject_id, unit_id = seed_subject_and_unit(db_path)

    mastery_id = record_mastery_update(
        db_path=db_path,
        session_id="session-1",
        subject_id=subject_id,
        unit_id=unit_id,
        concept="函数极限定义",
        level="basic_understanding",
        evidence="能说出极限关注趋近过程。",
        misconception="仍混淆点值和极限。",
        next_action="补一个反例判断题。",
    )

    with sqlite3.connect(db_path) as connection:
        mastery = connection.execute(
            """
            SELECT concept, level, evidence, misconception, next_action
            FROM mastery_records WHERE id = ?
            """,
            (mastery_id,),
        ).fetchone()
        event_count = connection.execute(
            "SELECT COUNT(*) FROM classroom_events WHERE event_type = 'mastery_updated'"
        ).fetchone()[0]

    assert mastery == (
        "函数极限定义",
        "basic_understanding",
        "能说出极限关注趋近过程。",
        "仍混淆点值和极限。",
        "补一个反例判断题。",
    )
    assert event_count == 1
