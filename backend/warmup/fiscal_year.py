from datetime import date


def fiscal_year(value: date) -> str:
    start_year = value.year if value.month >= 4 else value.year - 1
    end_year = (start_year + 1) % 100
    return f"FY{start_year}-{end_year:02d}"
