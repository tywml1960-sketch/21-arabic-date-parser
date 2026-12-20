import unittest
from datetime import date

from arabic_dates import describe, parse_date
from arabic_dates.cli import main

TODAY = date(2026, 12, 20)  # a Sunday


class TestRelative(unittest.TestCase):
    def test_today(self):
        self.assertEqual(parse_date("النهاردة", TODAY), TODAY)

    def test_tomorrow(self):
        self.assertEqual(parse_date("بكرة", TODAY), date(2026, 12, 21))

    def test_day_after_tomorrow(self):
        self.assertEqual(parse_date("بعد بكرة", TODAY), date(2026, 12, 22))

    def test_yesterday(self):
        self.assertEqual(parse_date("امبارح", TODAY), date(2026, 12, 19))

    def test_after_n_days(self):
        self.assertEqual(parse_date("بعد 5 أيام", TODAY), date(2026, 12, 25))

    def test_before_n_days(self):
        self.assertEqual(parse_date("قبل 3 أيام", TODAY), date(2026, 12, 17))


class TestWeekday(unittest.TestCase):
    def test_next_monday(self):
        self.assertEqual(parse_date("الاتنين الجاي", TODAY), date(2026, 12, 21))

    def test_same_weekday_means_next_week(self):
        self.assertEqual(parse_date("الأحد", TODAY), date(2026, 12, 27))


class TestExplicit(unittest.TestCase):
    def test_day_month(self):
        self.assertEqual(parse_date("15 مارس", TODAY), date(2026, 3, 15))

    def test_numeric(self):
        self.assertEqual(parse_date("01/03/2027", TODAY), date(2027, 3, 1))

    def test_arabic_digits(self):
        self.assertEqual(parse_date("٢٥ ديسمبر", TODAY), date(2026, 12, 25))


class TestErrors(unittest.TestCase):
    def test_unknown_expression(self):
        with self.assertRaises(ValueError):
            parse_date("حاجة غريبة", TODAY)

    def test_type_error(self):
        with self.assertRaises(TypeError):
            parse_date(5, TODAY)  # type: ignore[arg-type]


class TestDescribe(unittest.TestCase):
    def test_words(self):
        self.assertEqual(describe(date(2026, 12, 21), TODAY), "بكرة")

    def test_fallback_iso(self):
        self.assertEqual(describe(date(2027, 1, 15), TODAY), "2027-01-15")


class TestCli(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(main(["بكرة", "--today", "2026-12-20"]), 0)

    def test_describe(self):
        self.assertEqual(main(["2026-12-22", "--today", "2026-12-20", "--describe"]), 0)

    def test_bad_expression(self):
        self.assertEqual(main(["؟؟", "--today", "2026-12-20"]), 1)


if __name__ == "__main__":
    unittest.main()
