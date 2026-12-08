from datetime import date, datetime
from decimal import Decimal

import pandas as pd

from data_pipeline.clean_sales import (
    clean_sales,
    normalise_region,
    parse_amount,
    parse_date,
    remove_duplicates,
    remove_test_rows,
)


def test_parse_date_supports_workbook_formats_and_excel_dates():
    assert parse_date("15/07/2026") == date(2026, 7, 15)
    assert parse_date("2026-09-28") == date(2026, 9, 28)
    assert parse_date("01-Apr-25") == date(2025, 4, 1)
    assert parse_date(datetime(2025, 4, 2, 12, 30)) == date(2025, 4, 2)


def test_parse_amount_handles_rupee_format_and_blanks():
    assert parse_amount("₹12,345.60") == Decimal("12345.60")
    assert parse_amount(2500) == Decimal("2500")
    assert parse_amount("  ") is None


def test_normalise_region_handles_case_spaces_and_initials():
    assert normalise_region(" north ") == "North"
    assert normalise_region("S") == "South"


def test_remove_duplicates_keeps_first_invoice_row():
    frame = pd.DataFrame({"Invoice No": ["INV-1", "INV-1", "INV-2"], "Qty": [1, 2, 3]})

    result = remove_duplicates(frame)

    assert result["Invoice No"].tolist() == ["INV-1", "INV-2"]
    assert result["Qty"].tolist() == [1, 3]


def test_remove_test_rows_ignores_case_and_surrounding_spaces():
    frame = pd.DataFrame(
        {"Dist Code": ["D001", " d999 "], "Invoice No": ["INV-1", "TEST-1"]}
    )

    result = remove_test_rows(frame)

    assert result["Invoice No"].tolist() == ["INV-1"]


def test_clean_sales_removes_tests_deduplicates_and_keeps_cn_returns():
    columns = [
        "Invoice No",
        "Invoice Date",
        "Region",
        "State",
        "Dist Code",
        "Distributor Name",
        "SKU Code",
        "SKU Name",
        "Brand",
        "Channel",
        "Qty",
        "Net Value (INR)",
    ]
    rows = [
        [
            "INV-1",
            "2026-01-02",
            "n",
            "Delhi",
            "D999",
            "TEST DIST",
            "em-1",
            "Oil",
            "B",
            "General Trade",
            1,
            10,
        ],
        [
            "INV-1",
            "2026-01-02",
            " north ",
            "Delhi",
            "D001",
            "  DELHI TRADERS ",
            " em-1 ",
            "Oil",
            "B",
            "General Trade",
            1,
            "₹10.00",
        ],
        [
            "INV-1",
            "2026-01-02",
            "North",
            "Delhi",
            "D001",
            "Delhi Traders",
            "EM-1",
            "Oil",
            "B",
            "General Trade",
            2,
            20,
        ],
        [
            "CN-1",
            "02/01/2026",
            "S",
            "Tamil Nadu",
            "D002",
            "CHENNAI TRADERS",
            "em-2",
            "Oil",
            "B",
            "General Trade",
            -1,
            -10,
        ],
        [
            "INV-2",
            "2026-01-02",
            "E",
            "Bihar",
            "D003",
            "PATNA TRADERS",
            "em-3",
            "Oil",
            "B",
            "General Trade",
            None,
            None,
        ],
        [
            "INV-3",
            "2026-01-02",
            "W",
            "Rajasthan",
            "D004",
            "JODHPUR AGENCIES",
            "em-4",
            "Oil",
            "B",
            "General Trade",
            -1,
            10,
        ],
        [
            "INV-4",
            "2026-01-02",
            "West",
            "Rajasthan",
            "D004",
            "JODHPUR AGENCIES",
            "em-4",
            "Oil",
            "B",
            "General Trade",
            1001,
            10,
        ],
        [
            "INV-5",
            "2026-01-02",
            "West",
            "Rajasthan",
            "D004",
            "JODHPUR AGENCIES",
            "em-5",
            "Oil",
            "B",
            "General Trade",
            1,
            None,
        ],
    ]
    clean, rejects = clean_sales(pd.DataFrame(rows, columns=columns))

    assert clean["invoice_no"].tolist() == ["INV-1", "CN-1"]
    assert clean["invoice_no"].is_unique
    assert clean["region"].tolist() == ["North", "South"]
    assert clean["distributor_name"].tolist() == ["Delhi Traders", "Chennai Traders"]
    assert clean["sku_code"].tolist() == ["EM-1", "EM-2"]
    assert clean["is_return"].tolist() == [False, True]
    assert clean.iloc[1]["qty"] == -1
    assert len(rejects) == 4
    blank_qty_reason = rejects.loc[rejects["invoice_no"] == "INV-2", "reason"].iloc[0]
    assert blank_qty_reason == "blank_qty"
    assert rejects.loc[rejects["invoice_no"] == "INV-5", "reason"].iloc[0] == (
        "blank_net_value"
    )
    assert rejects.loc[rejects["invoice_no"] == "INV-3", "reason"].iloc[0] == (
        "negative_qty_not_credit_note"
    )
    assert rejects.loc[rejects["invoice_no"] == "INV-4", "reason"].iloc[0] == (
        "qty_over_1000"
    )
