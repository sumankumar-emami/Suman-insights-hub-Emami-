"""Create the six-table sales schema and denormalized API view.

Revision ID: 0001_initial_schema
Revises:
"""

import sqlalchemy as sa

from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "regions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=32), nullable=False),
        sa.UniqueConstraint("name", name="uq_regions_name"),
    )
    op.create_table(
        "states",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("region_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["region_id"],
            ["regions.id"],
            name="fk_states_region_id_regions",
            ondelete="RESTRICT",
        ),
        sa.UniqueConstraint("name", name="uq_states_name"),
    )
    op.create_table(
        "distributors",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("distributor_code", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("state_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["state_id"],
            ["states.id"],
            name="fk_distributors_state_id_states",
            ondelete="RESTRICT",
        ),
        sa.UniqueConstraint("distributor_code", name="uq_distributors_code"),
    )
    op.create_table(
        "brands",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.UniqueConstraint("name", name="uq_brands_name"),
    )
    op.create_table(
        "skus",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("sku_code", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("brand_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["brand_id"],
            ["brands.id"],
            name="fk_skus_brand_id_brands",
            ondelete="RESTRICT",
        ),
        sa.UniqueConstraint("sku_code", name="uq_skus_code"),
    )
    op.create_table(
        "sales",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("invoice_no", sa.String(length=40), nullable=False),
        sa.Column("invoice_date", sa.Date(), nullable=False),
        sa.Column("distributor_id", sa.Integer(), nullable=False),
        sa.Column("sku_id", sa.Integer(), nullable=False),
        sa.Column("channel", sa.String(length=32), nullable=False),
        sa.Column("qty", sa.Integer(), nullable=False),
        sa.Column("net_value", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("is_return", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "(is_return AND qty < 0) OR (NOT is_return AND qty > 0)",
            name="ck_sales_return_quantity_sign",
        ),
        sa.ForeignKeyConstraint(
            ["distributor_id"],
            ["distributors.id"],
            name="fk_sales_distributor_id_distributors",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["sku_id"],
            ["skus.id"],
            name="fk_sales_sku_id_skus",
            ondelete="RESTRICT",
        ),
        sa.UniqueConstraint("invoice_no", name="uq_sales_invoice_no"),
    )
    op.execute("""
        CREATE VIEW v_sales_denorm AS
        SELECT
            sales.invoice_no,
            sales.invoice_date,
            regions.name AS region,
            states.name AS state,
            distributors.distributor_code AS dist_code,
            distributors.name AS distributor_name,
            skus.sku_code,
            skus.name AS sku_name,
            brands.name AS brand,
            sales.channel,
            sales.qty,
            sales.net_value,
            sales.is_return
        FROM sales
        JOIN distributors ON distributors.id = sales.distributor_id
        JOIN states ON states.id = distributors.state_id
        JOIN regions ON regions.id = states.region_id
        JOIN skus ON skus.id = sales.sku_id
        JOIN brands ON brands.id = skus.brand_id
    """)


def downgrade():
    op.execute("DROP VIEW IF EXISTS v_sales_denorm")
    op.drop_table("sales")
    op.drop_table("skus")
    op.drop_table("brands")
    op.drop_table("distributors")
    op.drop_table("states")
    op.drop_table("regions")
