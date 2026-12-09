from sqlalchemy import Engine, create_engine

from .config import DATABASE_URL


def create_database_engine(database_url: str | None = None) -> Engine:
    url = database_url or DATABASE_URL
    if not url:
        raise RuntimeError("DATABASE_URL is required for PostgreSQL access")
    return create_engine(url, pool_pre_ping=True)
