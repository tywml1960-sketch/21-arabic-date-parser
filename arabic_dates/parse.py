"""Parse everyday Arabic date expressions into real dates.

"بكرة", "بعد بكرة", "امبارح", "الأحد الجاي", "بعد ٣ أيام", "١٥ مارس" — the
expressions people actually type, not ISO strings. Ambiguity is resolved the
way a reader would: a weekday name means the coming one, not today.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

WEEKDAYS = {
    "السبت": 5, "الاحد": 6, "الأحد": 6, "الاتنين": 0, "الاثنين": 0, "الإثنين": 0,
    "التلات": 1, "الثلاثاء": 1, "الاربع": 2, "الأربع": 2, "الاربعاء": 2, "الأربعاء": 2,
    "الخميس": 3, "الجمعة": 4,
}

MONTHS = {
    "يناير": 1, "فبراير": 2, "مارس": 3, "ابريل": 4, "أبريل": 4, "مايو": 5, "يونيو": 6,
    "يوليو": 7, "اغسطس": 8, "أغسطس": 8, "سبتمبر": 9, "اكتوبر": 10, "أكتوبر": 10,
    "نوفمبر": 11, "ديسمبر": 12,
}

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

RELATIVE = {
    "النهاردة": 0, "النهارده": 0, "اليوم": 0,
    "بكرة": 1, "بكره": 1, "غدا": 1,
    "بعد بكرة": 2, "بعد بكره": 2,
    "امبارح": -1, "امس": -1, "أمس": -1,
    "اول امبارح": -2, "أول امبارح": -2,
}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.translate(ARABIC_DIGITS).strip().lower())


def parse_date(text: str, today: date | None = None) -> date:
    """Turn an Arabic expression into a date; raise ValueError when unsure."""
    if not isinstance(text, str):
        raise TypeError("parse_date() expects str")
    today = today or date.today()
    cleaned = _normalize(text)
    if not cleaned:
        raise ValueError("مفيش نص")

    for phrase, offset in RELATIVE.items():
        if cleaned == _normalize(phrase):
            return today + timedelta(days=offset)

    match = re.fullmatch(r"بعد (\d+) (يوم|أيام|ايام|يومين)", cleaned)
    if match:
        days = 2 if match.group(2) == "يومين" else int(match.group(1))
        return today + timedelta(days=days)
    match = re.fullmatch(r"قبل (\d+) (يوم|أيام|ايام)", cleaned)
    if match:
        return today - timedelta(days=int(match.group(1)))

    for name, weekday in WEEKDAYS.items():
        if name in cleaned:
            ahead = (weekday - today.weekday()) % 7
            if ahead == 0:
                ahead = 7  # "الأحد" means the coming Sunday, not today
            if "الجاي" in cleaned or "القادم" in cleaned or ahead:
                return today + timedelta(days=ahead)

    match = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?", cleaned)
    if match:
        day, month = int(match.group(1)), int(match.group(2))
        year = int(match.group(3)) if match.group(3) else today.year
        if year < 100:
            year += 2000
        return date(year, month, day)

    match = re.fullmatch(r"(\d{1,2})\s+([^\d\s]+)(?:\s+(\d{4}))?", cleaned)
    if match and match.group(2) in MONTHS:
        day, month = int(match.group(1)), MONTHS[match.group(2)]
        year = int(match.group(3)) if match.group(3) else today.year
        return date(year, month, day)

    raise ValueError(f"مش فاهم التعبير: {text}")


def describe(value: date, today: date | None = None) -> str:
    """The Arabic word for a date: النهاردة / بكرة / امبارح / else the ISO date."""
    today = today or date.today()
    delta = (value - today).days
    return {
        0: "النهاردة", 1: "بكرة", 2: "بعد بكرة", -1: "امبارح", -2: "أول امبارح",
    }.get(delta, value.isoformat())
