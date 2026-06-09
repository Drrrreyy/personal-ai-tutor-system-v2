"""Canonical constants for the local v2 tutor system."""

TRUST_LEVELS = {
    "verified",
    "parsed",
    "ai-located",
    "needs-check",
    "unusable",
}

MASTERY_LEVELS = {
    "not_started",
    "exposed",
    "basic_understanding",
    "passed",
    "fluent",
}

EVENT_TYPES = {
    "lesson_started",
    "question_asked",
    "answer_judged",
    "mastery_updated",
    "lesson_paused",
    "lesson_completed",
}

LESSON_CARD_STATUSES = {
    "draft",
    "verified",
    "taught",
    "archived",
}

MATERIAL_ROLES = {
    "primary_textbook",
    "exercise_book",
    "reference",
}

MATERIAL_SOURCE_TYPES = {
    "mineru_markdown",
    "mineru_json",
    "manual",
}

REQUIRED_LESSON_CARD_FIELDS = (
    "科目",
    "主教材",
    "教学单元",
    "小节",
    "资料来源",
    "可信度",
    "教材范围",
    "本节核心概念",
    "教材例题或练习",
    "AI 可用自编检查题",
    "常见误区",
    "过关标准",
    "不确定项",
)
