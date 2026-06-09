"""Classroom event and mastery persistence helpers."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional, Union

from scripts.tutor.constants import EVENT_TYPES, MASTERY_LEVELS


class EventError(ValueError):
    """Raised when an event or mastery update is invalid."""


def record_event(
    db_path: Union[str, Path],
    session_id: str,
    subject_id: int,
    unit_id: Optional[int],
    event_type: str,
    payload: Optional[Dict[str, Any]] = None,
) -> int:
    """Persist a classroom event and return its id."""
    if event_type not in EVENT_TYPES:
        raise EventError(f"event_type must be one of: {', '.join(sorted(EVENT_TYPES))}")

    payload_json = json.dumps(payload or {}, ensure_ascii=False)
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO classroom_events
                (session_id, subject_id, unit_id, event_type, payload_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, subject_id, unit_id, event_type, payload_json),
        )
        return int(cursor.lastrowid)


def record_mastery_update(
    db_path: Union[str, Path],
    session_id: str,
    subject_id: int,
    unit_id: Optional[int],
    concept: str,
    level: str,
    evidence: str,
    misconception: Optional[str] = None,
    next_action: Optional[str] = None,
) -> int:
    """Persist a mastery record and a matching `mastery_updated` event."""
    if level not in MASTERY_LEVELS:
        raise EventError(f"level must be one of: {', '.join(sorted(MASTERY_LEVELS))}")
    if level in {"passed", "fluent"} and not evidence.strip():
        raise EventError("evidence is required for passed or fluent mastery updates")

    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO mastery_records
                (subject_id, unit_id, concept, level, evidence, misconception, next_action)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (subject_id, unit_id, concept, level, evidence, misconception, next_action),
        )
        mastery_id = int(cursor.lastrowid)

        payload = {
            "mastery_record_id": mastery_id,
            "concept": concept,
            "level": level,
            "evidence": evidence,
            "misconception": misconception,
            "next_action": next_action,
        }
        connection.execute(
            """
            INSERT INTO classroom_events
                (session_id, subject_id, unit_id, event_type, payload_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                session_id,
                subject_id,
                unit_id,
                "mastery_updated",
                json.dumps(payload, ensure_ascii=False),
            ),
        )

    return mastery_id
