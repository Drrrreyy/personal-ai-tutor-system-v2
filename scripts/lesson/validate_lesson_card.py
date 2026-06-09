#!/usr/bin/env python3
"""Validate a lesson-card Markdown file."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.tutor.lesson_card import LessonCardValidationError, validate_lesson_card


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a lesson-card Markdown file.")
    parser.add_argument("lesson_card", help="Path to the lesson-card Markdown file")
    args = parser.parse_args()

    try:
        validate_lesson_card(args.lesson_card)
    except (OSError, LessonCardValidationError) as error:
        print(f"invalid lesson card: {error}", file=sys.stderr)
        return 1

    print("lesson card ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
