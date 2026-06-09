import json
from pathlib import Path

import pytest

from scripts.tutor.materials import MaterialError, extract_unit_by_heading, register_material


FIXTURE_CONTENT = Path("tests/fixtures/mineru_content.md")


def test_register_material_writes_manifest(tmp_path):
    manifest_path = tmp_path / "manifest.json"

    manifest = register_material(
        subject="数学一",
        title="fixture",
        content_path=FIXTURE_CONTENT,
        out_path=manifest_path,
    )

    saved = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest == saved
    assert saved["subject"] == "数学一"
    assert saved["title"] == "fixture"
    assert saved["source_type"] == "mineru_markdown"
    assert saved["trust_level"] == "parsed"
    assert saved["parsed_path"] == str(FIXTURE_CONTENT)


def test_extract_unit_by_heading_writes_markdown_with_metadata(tmp_path):
    output_path = tmp_path / "unit.md"

    unit_text = extract_unit_by_heading(
        content_path=FIXTURE_CONTENT,
        heading="函数极限",
        out_path=output_path,
    )

    saved = output_path.read_text(encoding="utf-8")
    assert unit_text == saved
    assert "可信度: parsed" in saved
    assert "教材范围: heading 函数极限" in saved
    assert "## 函数极限" in saved
    assert "## 连续性" not in saved


def test_extract_unit_by_heading_fails_when_heading_missing(tmp_path):
    with pytest.raises(MaterialError, match="heading not found"):
        extract_unit_by_heading(
            content_path=FIXTURE_CONTENT,
            heading="不存在的小节",
            out_path=tmp_path / "missing.md",
        )
