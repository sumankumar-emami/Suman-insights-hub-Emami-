from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum
from pathlib import Path

import pandas as pd


class UnknownSkuCodeError(LookupError):
    pass


class SalesRepository:
    """Load and query the cleaned sales CSV."""

    def __init__(self, csv_path: str | Path):
        self.csv_path = Path(csv_path)
        self.frame = pd.read_csv(self.csv_path)
        self.frame["invoice_date"] = pd.to_datetime(
            self.frame["invoice_date"], format="%Y-%m-%d"
        )
        self.frame["qty"] = pd.to_numeric(self.frame["qty"], errors="raise").astype(
            "int64"
        )
        self.frame["net_value"] = pd.to_numeric(self.frame["net_value"], errors="raise")
        self.frame["is_return"] = self.frame["is_return"].map(
            lambda value: str(value).strip().lower() == "true"
        )

    @staticmethod
    def _enum_value(value):
        return value.value if isinstance(value, Enum) else value

    def _filtered_frame(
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
        filtered = self.frame
        region = self._enum_value(region)
        channel = self._enum_value(channel)

        if region is not None:
            filtered = filtered.loc[filtered["region"] == region]
        if state is not None:
            filtered = filtered.loc[filtered["state"] == state]
        if brand is not None:
            filtered = filtered.loc[filtered["brand"] == brand]
        if sku_code is not None:
            known_skus = set(self.frame["sku_code"].dropna().astype(str))
            if str(sku_code) not in known_skus:
                raise UnknownSkuCodeError(str(sku_code))
            filtered = filtered.loc[filtered["sku_code"].astype(str) == str(sku_code)]
        if channel is not None:
            filtered = filtered.loc[filtered["channel"] == channel]
        if date_from is not None:
            filtered = filtered.loc[filtered["invoice_date"] >= pd.Timestamp(date_from)]
        if date_to is not None:
            filtered = filtered.loc[filtered["invoice_date"] <= pd.Timestamp(date_to)]
        if is_return is not None:
            filtered = filtered.loc[filtered["is_return"] == is_return]
        return filtered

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
        filtered = self._filtered_frame(
            region=region,
            state=state,
            brand=brand,
            sku_code=sku_code,
            channel=channel,
            date_from=date_from,
            date_to=date_to,
            is_return=is_return,
        )

        total = len(filtered)
        start = (page - 1) * page_size
        page_frame = filtered.iloc[start : start + page_size]
        items = []
        for record in page_frame.to_dict(orient="records"):
            record["invoice_date"] = record["invoice_date"].date()
            record["net_value"] = round(float(record["net_value"]), 2)
            record["qty"] = int(record["qty"])
            record["is_return"] = bool(record["is_return"])
            items.append(record)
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
        filtered = self._filtered_frame(
            region=region,
            state=state,
            brand=brand,
            sku_code=sku_code,
            channel=channel,
            date_from=date_from,
            date_to=date_to,
            is_return=is_return,
        )
        group_by = self._enum_value(group_by)
        order = self._enum_value(order)

        summary = {
            "net_value": round(float(filtered["net_value"].sum()), 2),
            "quantity": int(filtered["qty"].sum()),
            "row_count": len(filtered),
        }

        if group_by is None:
            return summary

        if group_by == "sku":
            group_column = "sku_code"
        elif group_by == "month":
            filtered = filtered.copy()
            filtered["_month"] = filtered["invoice_date"].dt.strftime("%Y-%m")
            group_column = "_month"
        else:
            group_column = group_by

        aggregations = {
            "net_value": ("net_value", "sum"),
            "quantity": ("qty", "sum"),
            "row_count": ("invoice_no", "size"),
        }
        if group_by == "sku":
            aggregations["label"] = ("sku_name", "first")
        grouped = (
            filtered.groupby(group_column, dropna=False)
            .agg(**aggregations)
            .reset_index()
        )
        if order is None:
            grouped = grouped.sort_values(group_column, kind="mergesort")
        else:
            grouped = grouped.sort_values(
                ["net_value", group_column],
                ascending=[order == "asc", True],
                kind="mergesort",
            )
        if limit is not None:
            grouped = grouped.head(limit)

        summary["groups"] = [
            {
                "name": str(record[group_column]),
                "label": (str(record["label"]) if group_by == "sku" else None),
                "net_value": round(float(record["net_value"]), 2),
                "quantity": int(record["quantity"]),
                "row_count": int(record["row_count"]),
            }
            for record in grouped.to_dict(orient="records")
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
        filtered = self._filtered_frame(
            region=region,
            state=state,
            brand=brand,
            sku_code=sku_code,
            channel=channel,
            date_from=date_from,
            date_to=date_to,
            is_return=is_return,
        )
        amounts = [Decimal(str(value)) for value in filtered["net_value"]]
        flags = filtered["is_return"].tolist()
        net_sales = sum(amounts, Decimal("0"))
        gross_sales = sum(
            (amount for amount, is_return in zip(amounts, flags) if not is_return),
            Decimal("0"),
        )
        returns_value = abs(
            sum(
                (amount for amount, is_return in zip(amounts, flags) if is_return),
                Decimal("0"),
            )
        )
        return_pct = (
            (returns_value / gross_sales * Decimal("100")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            if gross_sales
            else Decimal("0.00")
        )
        return {
            "net_sales": float(net_sales.quantize(Decimal("0.01"))),
            "quantity": int(filtered["qty"].sum()),
            "gross_sales": float(gross_sales.quantize(Decimal("0.01"))),
            "returns_value": float(returns_value.quantize(Decimal("0.01"))),
            "return_pct": float(return_pct),
            "active_distributors": int(filtered["dist_code"].nunique()),
            "active_skus": int(filtered["sku_code"].nunique()),
            "row_count": int(len(filtered)),
        }

    def distinct_regions(self):
        return sorted(self.frame["region"].dropna().astype(str).unique().tolist())

    def distinct_brands(self):
        return sorted(self.frame["brand"].dropna().astype(str).unique().tolist())

    def distinct_skus(self):
        return sorted(self.frame["sku_code"].dropna().astype(str).unique().tolist())

    def distinct_distributors(self):
        return sorted(
            self.frame["distributor_name"].dropna().astype(str).unique().tolist()
        )
