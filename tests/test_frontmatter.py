import pytest

from scripts.tutor.frontmatter import FrontmatterError, parse_frontmatter


def test_parse_frontmatter_returns_metadata_and_body():
    text = """---
科目: 数学一
可信度: parsed
教材范围: 第 1 页
---
# 函数极限

正文内容。
"""

    document = parse_frontmatter(text)

    assert document.metadata == {
        "科目": "数学一",
        "可信度": "parsed",
        "教材范围": "第 1 页",
    }
    assert document.body == "# 函数极限\n\n正文内容。\n"


def test_parse_frontmatter_allows_markdown_without_metadata():
    document = parse_frontmatter("# 标题\n\n正文\n")

    assert document.metadata == {}
    assert document.body == "# 标题\n\n正文\n"


def test_parse_frontmatter_rejects_missing_closing_delimiter():
    text = """---
科目: 数学一
# 函数极限
"""

    with pytest.raises(FrontmatterError, match="closing delimiter"):
        parse_frontmatter(text)


def test_parse_frontmatter_rejects_malformed_metadata_line():
    text = """---
科目 数学一
---
# 函数极限
"""

    with pytest.raises(FrontmatterError, match="key: value"):
        parse_frontmatter(text)
