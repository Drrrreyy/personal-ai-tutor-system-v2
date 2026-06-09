#!/usr/bin/env python3
"""Record classroom events or mastery updates into SQLite."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.tutor.events import EventError, record_event, record_mastery_update


def main() -> int:
    parser = argparse.ArgumentParser(description="Record a classroom event.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--subject-id", type=int, required=True)
    parser.add_argument("--unit-id", type=int)
    parser.add_argument("--event-type", required=True)
    parser.add_argument("--payload-json", default="{}")
    parser.add_argument("--concept")
    parser.add_argument("--level")
    parser.add_argument("--evidence", default="")
    parser.add_argument("--misconception")
    parser.add_argument("--next-action")
    args = parser.parse_args()

    try:
        if args.event_type == "mastery_updated":
            if not args.concept or not args.level:
                raise EventError("mastery_updated requires --concept and --level")
            record_id = record_mastery_update(
                db_path=args.db,
                session_id=args.session_id,
                subject_id=args.subject_id,
                unit_id=args.unit_id,
                concept=args.concept,
                level=args.level,
                evidence=args.evidence,
                misconception=args.misconception,
                next_action=args.next_action,
            )
            print(f"mastery record written: {record_id}")
        else:
            event_id = record_event(
                db_path=args.db,
                session_id=args.session_id,
                subject_id=args.subject_id,
                unit_id=args.unit_id,
                event_type=args.event_type,
                payload=json.loads(args.payload_json),
            )
            print(f"event written: {event_id}")
    except (json.JSONDecodeError, OSError, sqlite3.Error, EventError) as error:
        print(f"record event failed: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
