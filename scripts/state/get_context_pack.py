#!/usr/bin/env python3
"""Print a minimal classroom context pack as JSON."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.tutor.context_pack import build_context_pack
from scripts.tutor.lesson_card import LessonCardValidationError


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a minimal context pack.")
    parser.add_argument("--lesson-card", required=True, help="Path to a lesson-card Markdown file")
    args = parser.parse_args()

    try:
        context_pack = build_context_pack(args.lesson_card)
    except (OSError, LessonCardValidationError) as error:
        print(f"context pack failed: {error}", file=sys.stderr)
        return 1

    print(json.dumps(context_pack, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
