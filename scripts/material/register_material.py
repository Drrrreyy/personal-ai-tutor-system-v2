#!/usr/bin/env python3
"""Register a local parsed material manifest."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.tutor.materials import MaterialError, register_material


def main() -> int:
    parser = argparse.ArgumentParser(description="Register a parsed material manifest.")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--content", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    try:
        register_material(
            subject=args.subject,
            title=args.title,
            content_path=args.content,
            out_path=args.out,
        )
    except (OSError, MaterialError) as error:
        print(f"material registration failed: {error}", file=sys.stderr)
        return 1

    print(f"material manifest written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
