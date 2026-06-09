#!/usr/bin/env python3
"""Export a classroom session note for Obsidian."""

import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.tutor.obsidian import export_session_note


def main() -> int:
    parser = argparse.ArgumentParser(description="Export a session note as Obsidian Markdown.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    try:
        export_session_note(db_path=args.db, session_id=args.session_id, out_path=args.out)
    except (OSError, sqlite3.Error) as error:
        print(f"obsidian export failed: {error}", file=sys.stderr)
        return 1

    print(f"obsidian note written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
