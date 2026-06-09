"""Lesson-card validation helpers."""

from pathlib import Path
from typing import Union

from scripts.tutor.constants import REQUIRED_LESSON_CARD_FIELDS, TRUST_LEVELS
from scripts.tutor.frontmatter import FrontmatterDocument, parse_frontmatter


class LessonCardValidationError(ValueError):
    """Raised when a lesson card cannot be used for classroom context."""


def validate_lesson_card(path: Union[str, Path]) -> FrontmatterDocument:
    """Validate a lesson-card Markdown file and return its parsed document."""
    card_path = Path(path)
    document = parse_frontmatter(card_path.read_text(encoding="utf-8"))

    missing_fields = [
        field
        for field in REQUIRED_LESSON_CARD_FIELDS
        if not document.metadata.get(field, "").strip()
    ]
    if missing_fields:
        raise LessonCardValidationError(
            "lesson card is missing required fields: " + ", ".join(missing_fields)
        )

    trust_level = document.metadata["可信度"]
    if trust_level not in TRUST_LEVELS:
        allowed = ", ".join(sorted(TRUST_LEVELS))
        raise LessonCardValidationError(
            f"lesson card 可信度 must be one of: {allowed}; got {trust_level}"
        )

    return document
