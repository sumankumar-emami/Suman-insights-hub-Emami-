from datetime import date
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Region(Base):
    __tablename__ = "regions"
    __table_args__ = (UniqueConstraint("name", name="uq_regions_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(32), nullable=False)


class State(Base):
    __tablename__ = "states"
    __table_args__ = (UniqueConstraint("name", name="uq_states_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    region_id: Mapped[int] = mapped_column(
        ForeignKey(
            "regions.id",
            name="fk_states_region_id_regions",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )


class Distributor(Base):
    __tablename__ = "distributors"
    __table_args__ = (
        UniqueConstraint("distributor_code", name="uq_distributors_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    distributor_code: Mapped[str] = mapped_column(String(16), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    state_id: Mapped[int] = mapped_column(
        ForeignKey(
            "states.id",
            name="fk_distributors_state_id_states",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )


class Brand(Base):
    __tablename__ = "brands"
    __table_args__ = (UniqueConstraint("name", name="uq_brands_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)


class SKU(Base):
    __tablename__ = "skus"
    __table_args__ = (UniqueConstraint("sku_code", name="uq_skus_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sku_code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    brand_id: Mapped[int] = mapped_column(
        ForeignKey(
            "brands.id",
            name="fk_skus_brand_id_brands",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )


class Sale(Base):
    __tablename__ = "sales"
    __table_args__ = (
        UniqueConstraint("invoice_no", name="uq_sales_invoice_no"),
        CheckConstraint(
            "(is_return AND qty < 0) OR (NOT is_return AND qty > 0)",
            name="ck_sales_return_quantity_sign",
        ),
        Index("ix_sales_invoice_date", "invoice_date"),
        Index("ix_sales_distributor_id", "distributor_id"),
        Index("ix_sales_sku_id", "sku_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_no: Mapped[str] = mapped_column(String(40), nullable=False)
    invoice_date: Mapped[date] = mapped_column(Date, nullable=False)
    distributor_id: Mapped[int] = mapped_column(
        ForeignKey(
            "distributors.id",
            name="fk_sales_distributor_id_distributors",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )
    sku_id: Mapped[int] = mapped_column(
        ForeignKey("skus.id", name="fk_sales_sku_id_skus", ondelete="RESTRICT"),
        nullable=False,
    )
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    qty: Mapped[int] = mapped_column(Integer, nullable=False)
    net_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    is_return: Mapped[bool] = mapped_column(Boolean, nullable=False)
