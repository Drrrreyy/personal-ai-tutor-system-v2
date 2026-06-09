import json
from pathlib import Path

import pytest

from scripts.tutor.context_pack import build_context_pack
from scripts.tutor.lesson_card import LessonCardValidationError


VALID_CARD = Path("tests/fixtures/lesson_card_valid.md")
INVALID_CARD = Path("tests/fixtures/lesson_card_missing_field.md")


def test_build_context_pack_includes_core_lesson_metadata():
    context_pack = build_context_pack(
        lesson_card_path=VALID_CARD,
        state_summary={"recent_events": [], "open_mastery": []},
    )

    assert context_pack["active_subject"] == "数学一"
    assert context_pack["lesson_card"]["path"] == str(VALID_CARD)
    assert context_pack["lesson_card"]["trust_level"] == "parsed"
    assert context_pack["lesson_card"]["unit"] == "第一章 函数与极限"
    assert context_pack["lesson_card"]["section"] == "函数极限"
    assert context_pack["state_summary"] == {"recent_events": [], "open_mastery": []}


def test_build_context_pack_excludes_full_parsed_textbook_content():
    context_pack = build_context_pack(lesson_card_path=VALID_CARD)
    encoded = json.dumps(context_pack, ensure_ascii=False)

    assert "判断 `lim_{x->0} x` 是否存在" not in encoded
    assert "本卡用于测试 lesson card 校验流程" not in encoded


def test_build_context_pack_rejects_invalid_lesson_card():
    with pytest.raises(LessonCardValidationError):
        build_context_pack(lesson_card_path=INVALID_CARD)
