from warmup.format_inr import format_inr


def test_formats_large_amount_with_indian_grouping():
    assert format_inr(6098455224 / 100) == "6,09,84,552.24"


def test_formats_amount_without_fractional_input():
    assert format_inr(100000) == "1,00,000.00"


def test_formats_negative_amount():
    assert format_inr(-1234.5) == "-1,234.50"
