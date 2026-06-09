import json
import sqlite3

import pytest

from scripts.tutor.db import initialize_schema
from scripts.tutor.events import EventError, record_event, record_mastery_update
from scripts.tutor.obsidian import export_session_note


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


def test_export_session_note_writes_markdown_summary(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    out_path = tmp_path / "obsidian" / "session-1.md"
    initialize_schema(db_path)
    subject_id, unit_id = seed_subject_and_unit(db_path)
    record_event(
        db_path=db_path,
        session_id="session-1",
        subject_id=subject_id,
        unit_id=unit_id,
        event_type="question_asked",
        payload={"question": "极限关注 x=0 的取值吗？"},
    )
    record_mastery_update(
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

    note = export_session_note(db_path=db_path, session_id="session-1", out_path=out_path)

    saved = out_path.read_text(encoding="utf-8")
    assert note == saved
    assert "# 课堂复盘：session-1" in saved
    assert "数学一" in saved
    assert "函数极限" in saved
    assert "question_asked" in saved
    assert "极限关注 x=0 的取值吗？" in saved
    assert "能说出极限关注趋近过程。" in saved
    assert "仍混淆点值和极限。" in saved
    assert "补一个反例判断题。" in saved


def test_export_session_note_does_not_update_database(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    initialize_schema(db_path)
    subject_id, unit_id = seed_subject_and_unit(db_path)
    record_event(
        db_path=db_path,
        session_id="session-1",
        subject_id=subject_id,
        unit_id=unit_id,
        event_type="question_asked",
        payload={"question": "demo"},
    )
    with sqlite3.connect(db_path) as connection:
        before = connection.execute("SELECT COUNT(*) FROM classroom_events").fetchone()[0]

    export_session_note(
        db_path=db_path,
        session_id="session-1",
        out_path=tmp_path / "note.md",
    )

    with sqlite3.connect(db_path) as connection:
        after = connection.execute("SELECT COUNT(*) FROM classroom_events").fetchone()[0]

    assert after == before
