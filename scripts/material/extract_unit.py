#!/usr/bin/env python3
"""Extract a current unit from parsed Markdown by heading."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.tutor.materials import MaterialError, extract_unit_by_heading


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract a parsed Markdown unit by heading.")
    parser.add_argument("--content", required=True)
    parser.add_argument("--heading", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    try:
        extract_unit_by_heading(
            content_path=args.content,
            heading=args.heading,
            out_path=args.out,
        )
    except (OSError, MaterialError) as error:
        print(f"unit extraction failed: {error}", file=sys.stderr)
        return 1

    print(f"unit written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
