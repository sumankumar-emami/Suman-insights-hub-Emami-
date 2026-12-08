import csv
import sqlite3

from data_pipeline.run_queries import (
    DEFAULT_SQL_PATH,
    EXPECTED_COLUMNS,
    load_sales_csv,
    read_queries,
)


def test_six_sql_queries_run_against_loaded_csv(tmp_path):
    csv_path = tmp_path / "clean_sales.csv"
    rows = [
        {
            "invoice_no": "INV-1",
            "invoice_date": "2025-04-01",
            "region": "North",
            "state": "Delhi",
            "dist_code": "D001",
            "distributor_name": "Delhi Traders",
            "sku_code": "EM-1",
            "sku_name": "Oil",
            "brand": "Brand",
            "channel": "General Trade",
            "qty": "10",
            "net_value": "100.00",
            "is_return": "False",
        },
        {
            "invoice_no": "CN-1",
            "invoice_date": "2025-04-02",
            "region": "North",
            "state": "Delhi",
            "dist_code": "D001",
            "distributor_name": "Delhi Traders",
            "sku_code": "EM-1",
            "sku_name": "Oil",
            "brand": "Brand",
            "channel": "General Trade",
            "qty": "-1",
            "net_value": "-10.00",
            "is_return": "True",
        },
        {
            "invoice_no": "INV-2",
            "invoice_date": "2025-05-01",
            "region": "South",
            "state": "Tamil Nadu",
            "dist_code": "D002",
            "distributor_name": "Chennai Traders",
            "sku_code": "EM-2",
            "sku_name": "Balm",
            "brand": "Brand",
            "channel": "Chemist",
            "qty": "20",
            "net_value": "200.00",
            "is_return": "False",
        },
        {
            "invoice_no": "INV-3",
            "invoice_date": "2025-05-02",
            "region": "East",
            "state": "Bihar",
            "dist_code": "D003",
            "distributor_name": "Patna Traders",
            "sku_code": "EM-3",
            "sku_name": "Cream",
            "brand": "Brand",
            "channel": "General Trade",
            "qty": "30",
            "net_value": "300.00",
            "is_return": "False",
        },
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=EXPECTED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    queries = read_queries(DEFAULT_SQL_PATH)
    assert len(queries) == 6
    with sqlite3.connect(":memory:") as connection:
        assert load_sales_csv(csv_path, connection) == 4
        results = [connection.execute(query).fetchall() for query in queries]

    assert results[0] == [(590, 59)]
    north_returns = next(row for row in results[4] if row[0] == "North")
    assert north_returns == ("North", 100, 10, 10)
    assert results[5] == [("D001", "Delhi Traders", 10)]
