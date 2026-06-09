from pathlib import Path

import pytest

from scripts.tutor.lesson_card import LessonCardValidationError, validate_lesson_card


FIXTURES = Path("tests/fixtures")


def test_valid_lesson_card_passes():
    result = validate_lesson_card(FIXTURES / "lesson_card_valid.md")

    assert result.metadata["科目"] == "数学一"
    assert result.metadata["可信度"] == "parsed"
    assert result.body.startswith("# 函数极限")


def test_missing_required_field_fails_with_field_name():
    with pytest.raises(LessonCardValidationError, match="过关标准"):
        validate_lesson_card(FIXTURES / "lesson_card_missing_field.md")


def test_invalid_trust_level_fails(tmp_path):
    source = (FIXTURES / "lesson_card_valid.md").read_text(encoding="utf-8")
    invalid_card = tmp_path / "invalid_trust.md"
    invalid_card.write_text(source.replace("可信度: parsed", "可信度: guessed"), encoding="utf-8")

    with pytest.raises(LessonCardValidationError, match="可信度"):
        validate_lesson_card(invalid_card)
