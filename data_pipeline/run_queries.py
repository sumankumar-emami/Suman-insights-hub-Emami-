"""Load clean_sales.csv into SQLite and print the results of queries.sql."""

import argparse
import csv
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV_PATH = PIPELINE_DIR / "output" / "clean_sales.csv"
DEFAULT_SQL_PATH = PIPELINE_DIR / "queries.sql"
EXPECTED_COLUMNS = (
    "invoice_no",
    "invoice_date",
    "region",
    "state",
    "dist_code",
    "distributor_name",
    "sku_code",
    "sku_name",
    "brand",
    "channel",
    "qty",
    "net_value",
    "is_return",
)


def _decimal(value, column, row_number):
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError(
            "Invalid {} on CSV row {}: {!r}".format(column, row_number, value)
        ) from error
    if not number.is_finite():
        raise ValueError("Non-finite {} on CSV row {}".format(column, row_number))
    return number


def load_sales_csv(csv_path, connection):
    """Load cleaned CSV rows into a typed SQLite sales table."""
    with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if tuple(reader.fieldnames or ()) != EXPECTED_COLUMNS:
            raise ValueError(
                "Unexpected clean CSV headers. Expected: {}".format(
                    ", ".join(EXPECTED_COLUMNS)
                )
            )

        connection.execute("DROP TABLE IF EXISTS sales")
        connection.execute("""
            CREATE TABLE sales (
                invoice_no TEXT NOT NULL UNIQUE,
                invoice_date TEXT NOT NULL,
                region TEXT NOT NULL,
                state TEXT NOT NULL,
                dist_code TEXT NOT NULL,
                distributor_name TEXT NOT NULL,
                sku_code TEXT NOT NULL,
                sku_name TEXT NOT NULL,
                brand TEXT NOT NULL,
                channel TEXT NOT NULL,
                qty INTEGER NOT NULL,
                net_value NUMERIC NOT NULL,
                is_return INTEGER NOT NULL CHECK (is_return IN (0, 1))
            )
            """)

        insert_sql = """
            INSERT INTO sales (
                invoice_no, invoice_date, region, state, dist_code,
                distributor_name, sku_code, sku_name, brand, channel,
                qty, net_value, is_return
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        rows = []
        for row_number, row in enumerate(reader, start=2):
            quantity = _decimal(row["qty"], "qty", row_number)
            if quantity != quantity.to_integral_value():
                raise ValueError("Non-integer qty on CSV row {}".format(row_number))

            return_value = row["is_return"].strip().casefold()
            if return_value not in {"true", "false"}:
                raise ValueError(
                    "Invalid is_return on CSV row {}: {!r}".format(
                        row_number, row["is_return"]
                    )
                )

            rows.append(
                (
                    row["invoice_no"],
                    row["invoice_date"],
                    row["region"],
                    row["state"],
                    row["dist_code"],
                    row["distributor_name"],
                    row["sku_code"],
                    row["sku_name"],
                    row["brand"],
                    row["channel"],
                    int(quantity),
                    str(_decimal(row["net_value"], "net_value", row_number)),
                    int(return_value == "true"),
                )
            )

        connection.executemany(insert_sql, rows)
    return len(rows)


def read_queries(sql_path):
    """Return semicolon-separated SQL statements, ignoring empty sections."""
    text = Path(sql_path).read_text(encoding="utf-8")
    return [statement.strip() for statement in text.split(";") if statement.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH)
    parser.add_argument("--sql", type=Path, default=DEFAULT_SQL_PATH)
    args = parser.parse_args()

    queries = read_queries(args.sql)
    with sqlite3.connect(":memory:") as connection:
        count = load_sales_csv(args.csv, connection)
        print("Loaded {} rows into an in-memory SQLite database.".format(count))
        for number, query in enumerate(queries, start=1):
            cursor = connection.execute(query)
            print("\nQ{}: {}".format(number, cursor.description[0][0]))
            print(" | ".join(column[0] for column in cursor.description))
            for result in cursor.fetchall():
                print(" | ".join(str(value) for value in result))


if __name__ == "__main__":
    main()
