"""CLI: one expression in, one date out."""

from __future__ import annotations

import argparse
import sys
from datetime import date

from .parse import describe, parse_date


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arabic-dates", description="افهم التاريخ بالعامية")
    parser.add_argument("text")
    parser.add_argument("--today", help="اعتبر النهاردة التاريخ ده (YYYY-MM-DD)")
    parser.add_argument("--describe", action="store_true", help="حوّل تاريخ لكلام")
    args = parser.parse_args(argv)

    today = date.fromisoformat(args.today) if args.today else None
    try:
        if args.describe:
            print(describe(date.fromisoformat(args.text), today=today))
        else:
            print(parse_date(args.text, today=today).isoformat())
    except (ValueError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
