from scripts.seed_db import _load_master_data


def test_master_workbook_contains_all_five_expected_master_lists():
    master_data = _load_master_data()

    assert {sheet: len(data) for sheet, data in master_data.items()} == {
        "Regions": 4,
        "States": 12,
        "Distributors": 24,
        "Brands": 8,
        "SKUs": 23,
    }
