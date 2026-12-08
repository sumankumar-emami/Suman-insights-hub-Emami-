"""Clean the synthetic Week 2 secondary-sales workbook."""

import argparse
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT_PATH = (
    PROJECT_ROOT / "datasets" / "week02" / "week02_secondary_sales_raw.xlsx"
)
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data_pipeline" / "output"
REQUIRED_COLUMNS = {
    "Invoice No",
    "Invoice Date",
    "Region",
    "Dist Code",
    "Distributor Name",
    "SKU Code",
    "Qty",
    "Net Value (INR)",
}
COLUMN_RENAMES = {
    "Invoice No": "invoice_no",
    "Invoice Date": "invoice_date",
    "Region": "region",
    "State": "state",
    "Dist Code": "dist_code",
    "Distributor Name": "distributor_name",
    "SKU Code": "sku_code",
    "SKU Name": "sku_name",
    "Brand": "brand",
    "Channel": "channel",
    "Qty": "qty",
    "Net Value (INR)": "net_value",
}


def parse_date(value):
    """Parse supported workbook date values to ``datetime.date``."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if pd.isna(value):
        raise ValueError("Invoice Date is blank")

    text = str(value).strip()
    date_format = "%d/%m/%Y" if "/" in text else None
    formats = [date_format] if date_format else ["%Y-%m-%d", "%d-%b-%y"]
    for candidate in formats:
        try:
            return datetime.strptime(text, candidate).date()
        except ValueError:
            continue
    raise ValueError("Unsupported Invoice Date: {!r}".format(value))


def parse_amount(value):
    """Convert numeric or rupee-formatted values to Decimal; blanks to None."""
    if pd.isna(value):
        return None

    text = str(value).strip().replace("₹", "").replace(",", "")
    if not text:
        return None
    try:
        return Decimal(text)
    except InvalidOperation as error:
        raise ValueError("Invalid Net Value (INR): {!r}".format(value)) from error


def normalise_region(value):
    """Map region names and one-letter codes to the four canonical names."""
    key = str(value).strip().casefold()
    regions = {
        "n": "North",
        "north": "North",
        "s": "South",
        "south": "South",
        "e": "East",
        "east": "East",
        "w": "West",
        "west": "West",
    }
    try:
        return regions[key]
    except KeyError as error:
        raise ValueError("Unknown Region: {!r}".format(value)) from error


def remove_test_rows(frame):
    """Remove test distributor rows before deduplication."""
    is_test = frame["Dist Code"].astype("string").str.strip().str.upper().eq("D999")
    return frame.loc[~is_test.fillna(False)].copy()


def remove_duplicates(frame):
    """Keep the first row for each invoice number."""
    return frame.drop_duplicates(subset=["Invoice No"], keep="first").copy()


def split_rejects(frame):
    """Separate rows that violate the README's quantity/value rules."""
    checks = (
        (frame["Qty"].isna(), "blank_qty"),
        (frame["Net Value (INR)"].isna(), "blank_net_value"),
        (
            frame["Qty"].lt(0) & ~frame["is_return"],
            "negative_qty_not_credit_note",
        ),
        (frame["Qty"].gt(1000), "qty_over_1000"),
    )

    reasons = pd.Series(pd.NA, index=frame.index, dtype="string")
    for mask, label in checks:
        first_reason = mask.fillna(False) & reasons.isna()
        reasons.loc[first_reason] = label

    rejected_mask = reasons.notna()
    clean = frame.loc[~rejected_mask].copy()
    rejects = frame.loc[rejected_mask].copy()
    rejects["reason"] = reasons.loc[rejected_mask]
    return clean, rejects


def clean_sales(frame):
    """Apply the workbook rules and return ``(clean_sales, rejects)``."""
    missing_columns = REQUIRED_COLUMNS.difference(frame.columns)
    if missing_columns:
        raise ValueError(
            "Missing required columns: {}".format(", ".join(sorted(missing_columns)))
        )

    data = remove_test_rows(frame)
    data = remove_duplicates(data)

    data["Invoice Date"] = data["Invoice Date"].map(parse_date)
    data["Region"] = data["Region"].map(normalise_region)
    data["Distributor Name"] = (
        data["Distributor Name"].astype("string").str.strip().str.title()
    )
    data["SKU Code"] = data["SKU Code"].astype("string").str.strip().str.upper()
    data["Qty"] = pd.to_numeric(
        data["Qty"].replace(r"^\s*$", pd.NA, regex=True), errors="raise"
    )
    data["Net Value (INR)"] = data["Net Value (INR)"].map(parse_amount)
    data["is_return"] = (
        data["Invoice No"].astype("string").str.upper().str.startswith("CN")
    )
    clean, rejects = split_rejects(data)
    return clean.rename(columns=COLUMN_RENAMES), rejects.rename(columns=COLUMN_RENAMES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    raw_sales = pd.read_excel(
        args.input,
        sheet_name="Raw Data",
        dtype={"Invoice No": "string", "Dist Code": "string", "SKU Code": "string"},
    )
    clean, rejects = clean_sales(raw_sales)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    clean_path = args.output_dir / "clean_sales.csv"
    rejects_path = args.output_dir / "rejects.csv"
    clean.to_csv(clean_path, index=False)
    rejects.to_csv(rejects_path, index=False)
    print("Clean rows: {} -> {}".format(len(clean), clean_path))
    print("Rejected rows: {} -> {}".format(len(rejects), rejects_path))


if __name__ == "__main__":
    main()
