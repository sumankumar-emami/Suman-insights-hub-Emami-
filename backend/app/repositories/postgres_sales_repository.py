from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum

from sqlalchemy import Engine, text

from .sales_repository import UnknownSkuCodeError

_GROUP_COLUMNS = {
    "region": "region",
    "state": "state",
    "brand": "brand",
    "sku": "sku_code",
    "channel": "channel",
    "month": "to_char(invoice_date, 'YYYY-MM')",
}


class PostgresSalesRepository:
    """Query sales stored in PostgreSQL through the denormalized view."""

    def __init__(self, engine: Engine):
        self.engine = engine

    @staticmethod
    def _value(value):
        return value.value if isinstance(value, Enum) else value

    def _where_clause(
        self,
        connection,
        *,
        region=None,
        state=None,
        brand=None,
        sku_code=None,
        channel=None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_return: bool | None = None,
    ):
        conditions = []
        parameters = {}
        filters = {
            "region": self._value(region),
            "state": state,
            "brand": brand,
            "sku_code": sku_code,
            "channel": self._value(channel),
            "date_from": date_from,
            "date_to": date_to,
            "is_return": is_return,
        }

        if sku_code is not None:
            exists = connection.execute(
                text("SELECT 1 FROM skus WHERE sku_code = :sku_code"),
                {"sku_code": str(sku_code)},
            ).first()
            if exists is None:
                raise UnknownSkuCodeError(str(sku_code))

        column_names = {
            "date_from": "invoice_date >= :date_from",
            "date_to": "invoice_date <= :date_to",
        }
        for name, value in filters.items():
            if value is None:
                continue
            if name in column_names:
                conditions.append(column_names[name])
            else:
                conditions.append(f"{name} = :{name}")
            parameters[name] = value

        where_clause = ""
        if conditions:
            where_clause = " WHERE " + " AND ".join(conditions)
        return where_clause, parameters

    def filter(
        self,
        *,
        region=None,
        state=None,
        brand=None,
        sku_code=None,
        channel=None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_return: bool | None = None,
        page: int = 1,
        page_size: int = 50,
    ):
        with self.engine.connect() as connection:
            where_clause, parameters = self._where_clause(
                connection,
                region=region,
                state=state,
                brand=brand,
                sku_code=sku_code,
                channel=channel,
                date_from=date_from,
                date_to=date_to,
                is_return=is_return,
            )
            total = connection.execute(
                text("SELECT COUNT(*) FROM v_sales_denorm" + where_clause),
                parameters,
            ).scalar_one()

            page_parameters = {
                **parameters,
                "limit": page_size,
                "offset": (page - 1) * page_size,
            }
            rows = connection.execute(
                text(
                    "SELECT invoice_no, invoice_date, region, state, dist_code, "
                    "distributor_name, sku_code, sku_name, brand, channel, qty, "
                    "net_value, is_return FROM v_sales_denorm"
                    + where_clause
                    + " ORDER BY invoice_date, invoice_no "
                    "LIMIT :limit OFFSET :offset"
                ),
                page_parameters,
            ).mappings()

            items = [dict(row) for row in rows]
        return items, total

    def aggregate(
        self,
        *,
        region=None,
        state=None,
        brand=None,
        sku_code=None,
        channel=None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_return: bool | None = None,
        group_by=None,
        order=None,
        limit: int | None = None,
    ):
        group_by = self._value(group_by)
        order = self._value(order)
        with self.engine.connect() as connection:
            where_clause, parameters = self._where_clause(
                connection,
                region=region,
                state=state,
                brand=brand,
                sku_code=sku_code,
                channel=channel,
                date_from=date_from,
                date_to=date_to,
                is_return=is_return,
            )
            totals = (
                connection.execute(
                    text(
                        "SELECT COALESCE(SUM(net_value), 0) AS net_value, "
                        "COALESCE(SUM(qty), 0) AS quantity, COUNT(*) AS row_count "
                        "FROM v_sales_denorm" + where_clause
                    ),
                    parameters,
                )
                .mappings()
                .one()
            )
            summary = {
                "net_value": totals["net_value"],
                "quantity": totals["quantity"],
                "row_count": totals["row_count"],
            }

            if group_by is None:
                return summary
            if group_by not in _GROUP_COLUMNS:
                raise ValueError("Unsupported group_by value: {!r}".format(group_by))

            group_expression = _GROUP_COLUMNS[group_by]
            label_expression = ", MIN(sku_name) AS label" if group_by == "sku" else ""
            if order is None:
                order_expression = " ORDER BY name"
            else:
                direction = "DESC" if order == "desc" else "ASC"
                order_expression = (
                    " ORDER BY SUM(net_value) " + direction + ", name ASC"
                )
            group_limit = " LIMIT :group_limit" if limit is not None else ""
            group_parameters = (
                {**parameters, "group_limit": limit}
                if limit is not None
                else parameters
            )
            grouped = connection.execute(
                text(
                    "SELECT "
                    + group_expression
                    + " AS name"
                    + label_expression
                    + ", COALESCE(SUM(net_value), 0) AS net_value, "
                    "COALESCE(SUM(qty), 0) AS quantity, COUNT(*) AS row_count "
                    "FROM v_sales_denorm"
                    + where_clause
                    + " GROUP BY name"
                    + order_expression
                    + group_limit
                ),
                group_parameters,
            ).mappings()
            summary["groups"] = [
                {
                    "name": str(row["name"]),
                    "label": row.get("label"),
                    "net_value": row["net_value"],
                    "quantity": row["quantity"],
                    "row_count": row["row_count"],
                }
                for row in grouped
            ]
        return summary

    def kpis(
        self,
        *,
        region=None,
        state=None,
        brand=None,
        sku_code=None,
        channel=None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_return: bool | None = None,
    ):
        with self.engine.connect() as connection:
            where_clause, parameters = self._where_clause(
                connection,
                region=region,
                state=state,
                brand=brand,
                sku_code=sku_code,
                channel=channel,
                date_from=date_from,
                date_to=date_to,
                is_return=is_return,
            )
            totals = (
                connection.execute(
                    text(
                        "SELECT COALESCE(SUM(net_value), 0) AS net_sales, "
                        "COALESCE(SUM(qty), 0) AS quantity, "
                        "COALESCE(SUM(CASE WHEN NOT is_return THEN net_value "
                        "ELSE 0 END), 0) AS gross_sales, "
                        "COALESCE(ABS(SUM(CASE WHEN is_return THEN net_value "
                        "ELSE 0 END)), 0) AS returns_value, "
                        "COUNT(DISTINCT dist_code) AS active_distributors, "
                        "COUNT(DISTINCT sku_code) AS active_skus, "
                        "COUNT(*) AS row_count "
                        "FROM v_sales_denorm" + where_clause
                    ),
                    parameters,
                )
                .mappings()
                .one()
            )

        gross_sales = Decimal(str(totals["gross_sales"]))
        returns_value = Decimal(str(totals["returns_value"]))
        return_pct = (
            (returns_value / gross_sales * Decimal("100")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            if gross_sales
            else Decimal("0.00")
        )
        return {
            "net_sales": round(float(totals["net_sales"]), 2),
            "quantity": int(totals["quantity"]),
            "gross_sales": round(float(gross_sales), 2),
            "returns_value": round(float(returns_value), 2),
            "return_pct": float(return_pct),
            "active_distributors": int(totals["active_distributors"]),
            "active_skus": int(totals["active_skus"]),
            "row_count": int(totals["row_count"]),
        }

    def _distinct(self, query):
        with self.engine.connect() as connection:
            return list(connection.execute(text(query)).scalars())

    def distinct_regions(self):
        return self._distinct("SELECT name FROM regions ORDER BY name")

    def distinct_brands(self):
        return self._distinct("SELECT name FROM brands ORDER BY name")

    def distinct_skus(self):
        return self._distinct("SELECT sku_code FROM skus ORDER BY sku_code")

    def distinct_distributors(self):
        return self._distinct("SELECT DISTINCT name FROM distributors ORDER BY name")
