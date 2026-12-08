from datetime import date

from warmup.fiscal_year import fiscal_year


def test_fiscal_year_on_last_day_of_march():
    assert fiscal_year(date(2026, 3, 31)) == "FY2025-26"


def test_fiscal_year_on_first_day_of_april():
    assert fiscal_year(date(2026, 4, 1)) == "FY2026-27"


def test_fiscal_year_during_the_year():
    assert fiscal_year(date(2024, 12, 15)) == "FY2024-25"
