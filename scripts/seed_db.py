"""Seed PostgreSQL master tables and sales from the project data files."""

import csv
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))
sys.path.insert(0, str(PROJECT_ROOT))

from app.config import DATABASE_URL  # noqa: E402
from app.database import create_database_engine  # noqa: E402
from app.models import SKU, Brand, Distributor, Region, Sale, State  # noqa: E402

MASTER_WORKBOOK_PATH = (
    PROJECT_ROOT / "datasets" / "week04" / "week04_sales_masters.xlsx"
)
CLEAN_CSV_PATH = PROJECT_ROOT / "data_pipeline" / "output" / "clean_sales.csv"
MASTER_SHEETS = {
    "Regions": {"region"},
    "States": {"state", "region"},
    "Distributors": {"distributor_code", "distributor_name", "state"},
    "Brands": {"brand"},
    "SKUs": {"sku_code", "sku_name", "brand"},
}
MASTER_TABLES = {
    "regions": Region,
    "states": State,
    "distributors": Distributor,
    "brands": Brand,
    "skus": SKU,
    "sales": Sale,
}


def _upsert_by(session: Session, model, key_name: str, values: dict):
    key_value = values[key_name]
    record = session.scalar(select(model).where(getattr(model, key_name) == key_value))
    if record is None:
        record = model(**values)
        session.add(record)
        session.flush()
    else:
        for field, value in values.items():
            setattr(record, field, value)
    return record


def _load_master_data():
    master_data = pd.read_excel(
        MASTER_WORKBOOK_PATH,
        sheet_name=None,
        dtype={
            "region": "string",
            "state": "string",
            "distributor_code": "string",
            "distributor_name": "string",
            "brand": "string",
            "sku_code": "string",
            "sku_name": "string",
        },
    )
    missing_sheets = set(MASTER_SHEETS).difference(master_data)
    if missing_sheets:
        raise ValueError(
            "Master workbook is missing sheets: {}".format(
                ", ".join(sorted(missing_sheets))
            )
        )

    for sheet_name, required_columns in MASTER_SHEETS.items():
        missing_columns = required_columns.difference(master_data[sheet_name].columns)
        if missing_columns:
            raise ValueError(
                "Sheet {} is missing columns: {}".format(
                    sheet_name, ", ".join(sorted(missing_columns))
                )
            )
    return master_data


def seed_database():
    if not DATABASE_URL:
        raise RuntimeError("Set DATABASE_URL in .env before seeding the database")

    masters = _load_master_data()
    engine = create_database_engine()
    try:
        with Session(engine) as session, session.begin():
            region_ids = {}
            for name in sorted(masters["Regions"]["region"].dropna().unique()):
                record = _upsert_by(session, Region, "name", {"name": name})
                region_ids[name] = record.id

            state_ids = {}
            state_regions = masters["States"].drop_duplicates()
            for row in state_regions.sort_values("state").itertuples(index=False):
                record = _upsert_by(
                    session,
                    State,
                    "name",
                    {"name": row.state, "region_id": region_ids[row.region]},
                )
                state_ids[row.state] = record.id

            distributor_ids = {}
            distributor_rows = masters["Distributors"].drop_duplicates()
            for row in distributor_rows.sort_values("distributor_code").itertuples(
                index=False
            ):
                record = _upsert_by(
                    session,
                    Distributor,
                    "distributor_code",
                    {
                        "distributor_code": row.distributor_code,
                        "name": row.distributor_name,
                        "state_id": state_ids[row.state],
                    },
                )
                distributor_ids[row.distributor_code] = record.id

            brand_ids = {}
            for name in sorted(masters["Brands"]["brand"].dropna().unique()):
                record = _upsert_by(session, Brand, "name", {"name": name})
                brand_ids[name] = record.id

            sku_ids = {}
            sku_rows = masters["SKUs"].drop_duplicates()
            for row in sku_rows.sort_values("sku_code").itertuples(index=False):
                record = _upsert_by(
                    session,
                    SKU,
                    "sku_code",
                    {
                        "sku_code": row.sku_code,
                        "name": row.sku_name,
                        "brand_id": brand_ids[row.brand],
                    },
                )
                sku_ids[row.sku_code] = record.id

            existing_invoice_numbers = set(
                session.scalars(select(Sale.invoice_no)).all()
            )
            new_sales = []
            with CLEAN_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as source:
                reader = csv.DictReader(source)
                required = {
                    "invoice_no",
                    "invoice_date",
                    "dist_code",
                    "sku_code",
                    "channel",
                    "qty",
                    "net_value",
                    "is_return",
                }
                missing = required.difference(reader.fieldnames or [])
                if missing:
                    raise ValueError(
                        "Clean sales CSV is missing columns: {}".format(
                            ", ".join(sorted(missing))
                        )
                    )

                for row in reader:
                    if row["invoice_no"] in existing_invoice_numbers:
                        continue
                    is_return_text = row["is_return"].strip().lower()
                    if is_return_text not in {"true", "false"}:
                        raise ValueError(
                            "Invalid is_return for invoice {}".format(row["invoice_no"])
                        )
                    quantity = Decimal(row["qty"])
                    if quantity != quantity.to_integral_value():
                        raise ValueError(
                            "Quantity must be a whole number for invoice {}".format(
                                row["invoice_no"]
                            )
                        )
                    new_sales.append(
                        Sale(
                            invoice_no=row["invoice_no"],
                            invoice_date=date.fromisoformat(row["invoice_date"]),
                            distributor_id=distributor_ids[row["dist_code"]],
                            sku_id=sku_ids[row["sku_code"]],
                            channel=row["channel"],
                            qty=int(quantity),
                            net_value=Decimal(row["net_value"]),
                            is_return=is_return_text == "true",
                        )
                    )

            session.add_all(new_sales)
            session.flush()

            for table_name, model in MASTER_TABLES.items():
                count = session.scalar(select(func.count()).select_from(model))
                print("{}: {}".format(table_name, count))
            print("new sales inserted: {}".format(len(new_sales)))
    finally:
        engine.dispose()


if __name__ == "__main__":
    seed_database()
