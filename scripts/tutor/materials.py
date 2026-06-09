"""Material registration and unit extraction helpers."""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union


class MaterialError(ValueError):
    """Raised when parsed material cannot be registered or extracted."""


def register_material(
    subject: str,
    title: str,
    content_path: Union[str, Path],
    out_path: Union[str, Path],
) -> Dict[str, str]:
    """Write a parsed-material manifest and return it."""
    parsed_path = Path(content_path)
    if not parsed_path.exists():
        raise MaterialError(f"content path does not exist: {parsed_path}")

    manifest = {
        "subject": subject,
        "title": title,
        "role": "primary_textbook",
        "source_type": "mineru_markdown",
        "parsed_path": str(parsed_path),
        "trust_level": "parsed",
    }

    output_path = Path(out_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def extract_unit_by_heading(
    content_path: Union[str, Path],
    heading: str,
    out_path: Union[str, Path],
) -> str:
    """Extract a Markdown section by heading and write it with source metadata."""
    parsed_path = Path(content_path)
    lines = parsed_path.read_text(encoding="utf-8").splitlines(keepends=True)
    heading_index, heading_level = _find_heading(lines, heading)
    if heading_index is None or heading_level is None:
        raise MaterialError(f"heading not found: {heading}")

    end_index = _find_section_end(lines, heading_index + 1, heading_level)
    section = "".join(lines[heading_index:end_index])
    unit_text = _unit_frontmatter(parsed_path, heading) + section

    output_path = Path(out_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(unit_text, encoding="utf-8")
    return unit_text


def _find_heading(lines: List[str], heading: str) -> Tuple[Optional[int], Optional[int]]:
    for index, line in enumerate(lines):
        level, title = _parse_heading(line)
        if level is not None and title == heading:
            return index, level
    return None, None


def _find_section_end(lines: List[str], start_index: int, heading_level: int) -> int:
    for index in range(start_index, len(lines)):
        level, _title = _parse_heading(lines[index])
        if level is not None and level <= heading_level:
            return index
    return len(lines)


def _parse_heading(line: str) -> Tuple[Optional[int], Optional[str]]:
    stripped = line.strip()
    if not stripped.startswith("#"):
        return None, None
    hashes = len(stripped) - len(stripped.lstrip("#"))
    if hashes == 0 or hashes > 6 or not stripped[hashes:].startswith(" "):
        return None, None
    return hashes, stripped[hashes:].strip()


def _unit_frontmatter(parsed_path: Path, heading: str) -> str:
    return (
        "---\n"
        f"资料来源: {parsed_path}\n"
        "可信度: parsed\n"
        f"教材范围: heading {heading}\n"
        "---\n"
    )
