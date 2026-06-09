"""Build minimal classroom context packs."""

from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Union

from scripts.tutor.lesson_card import validate_lesson_card


def build_context_pack(
    lesson_card_path: Union[str, Path],
    state_summary: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a token-small context pack from a validated lesson card."""
    path = Path(lesson_card_path)
    document = validate_lesson_card(path)
    metadata = document.metadata

    return {
        "active_subject": metadata["科目"],
        "lesson_card": {
            "path": str(path),
            "main_material": metadata["主教材"],
            "unit": metadata["教学单元"],
            "section": metadata["小节"],
            "source": metadata["资料来源"],
            "source_range": metadata["教材范围"],
            "trust_level": metadata["可信度"],
            "pass_criteria": metadata["过关标准"],
            "uncertainty": metadata["不确定项"],
        },
        "state_summary": dict(state_summary or {"recent_events": [], "open_mastery": []}),
    }
