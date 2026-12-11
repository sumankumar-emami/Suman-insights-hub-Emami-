from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class RegionEnum(str, Enum):
    NORTH = "North"
    SOUTH = "South"
    EAST = "East"
    WEST = "West"


class ChannelEnum(str, Enum):
    CHEMIST = "Chemist"
    GENERAL_TRADE = "General Trade"
    MODERN_TRADE = "Modern Trade"


class GroupByEnum(str, Enum):
    REGION = "region"
    STATE = "state"
    BRAND = "brand"
    SKU = "sku"
    CHANNEL = "channel"
    MONTH = "month"


class SalesFilters(BaseModel):
    region: RegionEnum | None = None
    state: str | None = None
    brand: str | None = None
    sku_code: str | None = None
    channel: ChannelEnum | None = None
    date_from: date | None = None
    date_to: date | None = None
    is_return: bool | None = None


class SummaryFilters(SalesFilters):
    group_by: GroupByEnum | None = None
    order: Literal["asc", "desc"] | None = None
    limit: int | None = Field(default=None, ge=1, le=100)


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=200)


class SaleItem(BaseModel):
    invoice_no: str
    invoice_date: date
    region: str
    state: str
    dist_code: str
    distributor_name: str
    sku_code: str
    sku_name: str
    brand: str
    channel: str
    qty: int
    net_value: float
    is_return: bool


class PaginatedSales(BaseModel):
    items: list[SaleItem]
    page: int
    page_size: int
    total: int


class SummaryGroup(BaseModel):
    name: str
    label: str | None = None
    net_value: float
    quantity: int
    row_count: int


class AggregatedSummary(BaseModel):
    net_value: float
    quantity: int
    row_count: int
    groups: list[SummaryGroup] | None = None


class KpiSummary(BaseModel):
    net_sales: float
    quantity: int
    gross_sales: float
    returns_value: float
    return_pct: float
    active_distributors: int
    active_skus: int
    row_count: int


class HealthResponse(BaseModel):
    status: Literal["ok"]
