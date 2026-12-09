"""Add indexes used by sales searches.

Revision ID: 0002_add_indexes
Revises: 0001_initial_schema
"""

from alembic import op

revision = "0002_add_indexes"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index("ix_sales_invoice_date", "sales", ["invoice_date"])
    op.create_index("ix_sales_distributor_id", "sales", ["distributor_id"])
    op.create_index("ix_sales_sku_id", "sales", ["sku_id"])


def downgrade():
    op.drop_index("ix_sales_sku_id", table_name="sales")
    op.drop_index("ix_sales_distributor_id", table_name="sales")
    op.drop_index("ix_sales_invoice_date", table_name="sales")
