"""One-way Obsidian Markdown export helpers."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Union


def export_session_note(db_path: Union[str, Path], session_id: str, out_path: Union[str, Path]) -> str:
    """Export a session summary as Markdown without mutating SQLite state."""
    events = _load_events(db_path, session_id)
    mastery_records = _load_mastery_records(db_path, session_id)
    note = _render_session_note(session_id, events, mastery_records)

    output_path = Path(out_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(note, encoding="utf-8")
    return note


def _load_events(db_path: Union[str, Path], session_id: str) -> List[Dict[str, Any]]:
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT
                classroom_events.event_type,
                classroom_events.payload_json,
                classroom_events.created_at,
                subjects.name AS subject_name,
                units.title AS unit_title
            FROM classroom_events
            JOIN subjects ON subjects.id = classroom_events.subject_id
            LEFT JOIN units ON units.id = classroom_events.unit_id
            WHERE classroom_events.session_id = ?
            ORDER BY classroom_events.id
            """,
            (session_id,),
        ).fetchall()

    events = []
    for row in rows:
        events.append(
            {
                "event_type": row["event_type"],
                "payload": json.loads(row["payload_json"]),
                "created_at": row["created_at"],
                "subject_name": row["subject_name"],
                "unit_title": row["unit_title"] or "未绑定单元",
            }
        )
    return events


def _load_mastery_records(db_path: Union[str, Path], session_id: str) -> List[Dict[str, Any]]:
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT DISTINCT
                mastery_records.concept,
                mastery_records.level,
                mastery_records.evidence,
                mastery_records.misconception,
                mastery_records.next_action,
                subjects.name AS subject_name,
                units.title AS unit_title
            FROM mastery_records
            JOIN classroom_events ON classroom_events.unit_id IS mastery_records.unit_id
                AND classroom_events.subject_id = mastery_records.subject_id
            JOIN subjects ON subjects.id = mastery_records.subject_id
            LEFT JOIN units ON units.id = mastery_records.unit_id
            WHERE classroom_events.session_id = ?
            ORDER BY mastery_records.id
            """,
            (session_id,),
        ).fetchall()

    return [dict(row) for row in rows]


def _render_session_note(
    session_id: str,
    events: List[Dict[str, Any]],
    mastery_records: List[Dict[str, Any]],
) -> str:
    subject = events[0]["subject_name"] if events else "未绑定科目"
    unit = events[0]["unit_title"] if events else "未绑定单元"

    lines = [
        f"# 课堂复盘：{session_id}",
        "",
        "## 基本信息",
        "",
        f"- 科目：{subject}",
        f"- 单元：{unit}",
        "",
        "## 课堂事件",
        "",
    ]

    if events:
        for event in events:
            lines.append(f"- `{event['event_type']}`：{_format_payload(event['payload'])}")
    else:
        lines.append("- 暂无课堂事件。")

    lines.extend(["", "## 掌握证据", ""])
    if mastery_records:
        for record in mastery_records:
            lines.extend(
                [
                    f"### {record['concept']}",
                    "",
                    f"- 等级：`{record['level']}`",
                    f"- 证据：{record['evidence']}",
                    f"- 误区：{record['misconception'] or '无'}",
                    f"- 下一步：{record['next_action'] or '无'}",
                    "",
                ]
            )
    else:
        lines.append("- 暂无掌握记录。")

    return "\n".join(lines).rstrip() + "\n"


def _format_payload(payload: Dict[str, Any]) -> str:
    if not payload:
        return "无 payload"
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)
