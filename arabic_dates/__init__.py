"""arabic_dates — يفهم التواريخ اللي بنقولها بالعامية ويحوّلها لتاريخ."""

from .parse import describe, parse_date

__all__ = ["describe", "parse_date"]
__version__ = "1.0.0"
