"""Minimal frontmatter parsing for lesson-card Markdown files."""

from dataclasses import dataclass


class FrontmatterError(ValueError):
    """Raised when Markdown frontmatter is malformed."""


@dataclass(frozen=True)
class FrontmatterDocument:
    metadata: dict[str, str]
    body: str


def parse_frontmatter(text: str) -> FrontmatterDocument:
    """Parse simple `key: value` frontmatter from Markdown text."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return FrontmatterDocument(metadata={}, body=text)

    closing_index = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            closing_index = index
            break

    if closing_index is None:
        raise FrontmatterError("frontmatter is missing closing delimiter")

    metadata = _parse_metadata_lines(lines[1:closing_index])
    body = "".join(lines[closing_index + 1 :])
    return FrontmatterDocument(metadata=metadata, body=body)


def _parse_metadata_lines(lines: list[str]) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if ":" not in line:
            raise FrontmatterError("frontmatter metadata must use key: value lines")
        key, value = line.split(":", 1)
        key = key.strip()
        if not key:
            raise FrontmatterError("frontmatter metadata keys cannot be empty")
        metadata[key] = value.strip()
    return metadata
