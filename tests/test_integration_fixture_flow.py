import json
import sqlite3

import pytest

from scripts.tutor.context_pack import build_context_pack
from scripts.tutor.db import initialize_schema
from scripts.tutor.events import EventError, record_event, record_mastery_update
from scripts.tutor.lesson_card import validate_lesson_card
from scripts.tutor.materials import extract_unit_by_heading, register_material
from scripts.tutor.obsidian import export_session_note


def test_end_to_end_fixture_flow(tmp_path):
    manifest_path = tmp_path / "manifest.json"
    unit_path = tmp_path / "unit.md"
    db_path = tmp_path / "tutor.sqlite"
    obsidian_path = tmp_path / "obsidian" / "session-1.md"

    manifest = register_material(
        subject="数学一",
        title="fixture",
        content_path="tests/fixtures/mineru_content.md",
        out_path=manifest_path,
    )
    unit_text = extract_unit_by_heading(
        content_path="tests/fixtures/mineru_content.md",
        heading="函数极限",
        out_path=unit_path,
    )
    lesson_card = validate_lesson_card("tests/fixtures/lesson_card_valid.md")
    context_pack = build_context_pack("tests/fixtures/lesson_card_valid.md")

    initialize_schema(db_path)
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
    note = export_session_note(
        db_path=db_path,
        session_id="session-1",
        out_path=obsidian_path,
    )

    assert json.loads(manifest_path.read_text(encoding="utf-8")) == manifest
    assert manifest["trust_level"] == "parsed"
    assert "## 函数极限" in unit_text
    assert "## 连续性" not in unit_text
    assert lesson_card.metadata["可信度"] == "parsed"
    assert context_pack["active_subject"] == "数学一"
    assert "判断 `lim_{x->0} x` 是否存在" not in json.dumps(
        context_pack,
        ensure_ascii=False,
    )
    assert "能说出极限关注趋近过程。" in note
    assert obsidian_path.exists()


def test_end_to_end_fixture_flow_requires_evidence_for_passed(tmp_path):
    db_path = tmp_path / "tutor.sqlite"
    initialize_schema(db_path)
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
