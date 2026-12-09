import uuid

import pytest
from app.config import REPOSITORY
from app.database import create_database_engine
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

pytestmark = pytest.mark.skipif(
    REPOSITORY != "postgres",
    reason="PostgreSQL constraint tests run with REPOSITORY=postgres",
)


@pytest.fixture(scope="module")
def engine():
    database_engine = create_database_engine()
    yield database_engine
    database_engine.dispose()


def _insert_values(engine, *, quantity, is_return, sku_id=None):
    with engine.connect() as connection:
        distributor_id = connection.execute(
            text("SELECT id FROM distributors ORDER BY id LIMIT 1")
        ).scalar_one()
        valid_sku_id = connection.execute(
            text("SELECT id FROM skus ORDER BY id LIMIT 1")
        ).scalar_one()

    return {
        "invoice_no": "DB-TEST-{}".format(uuid.uuid4().hex),
        "distributor_id": distributor_id,
        "sku_id": valid_sku_id if sku_id is None else sku_id,
        "quantity": quantity,
        "is_return": is_return,
    }


def test_database_rejects_positive_quantity_for_return(engine):
    values = _insert_values(engine, quantity=1, is_return=True)
    with pytest.raises(IntegrityError):
        with engine.begin() as connection:
            connection.execute(
                text("""
                    INSERT INTO sales (
                        invoice_no, invoice_date, distributor_id, sku_id,
                        channel, qty, net_value, is_return
                    ) VALUES (
                        :invoice_no, DATE '2026-01-01', :distributor_id, :sku_id,
                        'Chemist', :quantity, 1.00, :is_return
                    )
                """),
                values,
            )


def test_database_rejects_sale_with_missing_sku_foreign_key(engine):
    values = _insert_values(
        engine,
        quantity=1,
        is_return=False,
        sku_id=-1,
    )
    with pytest.raises(IntegrityError):
        with engine.begin() as connection:
            connection.execute(
                text("""
                    INSERT INTO sales (
                        invoice_no, invoice_date, distributor_id, sku_id,
                        channel, qty, net_value, is_return
                    ) VALUES (
                        :invoice_no, DATE '2026-01-01', :distributor_id, :sku_id,
                        'Chemist', :quantity, 1.00, :is_return
                    )
                """),
                values,
            )
