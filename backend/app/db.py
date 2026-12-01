"""The one database engine, shared by the API and by Alembic."""

import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url

# Same database as CI (.github/workflows/code.yml) and compose.yaml.
DEFAULT_URL = "postgresql://postgres:postgres@localhost:5432/twen_test"


def database_url(raw: str | None = None) -> URL:
    """DATABASE_URL, set to use the psycopg 3 driver.

    CI and most hosts give a plain postgresql:// URL. SQLAlchemy would open that with the
    older psycopg2 driver, which we don't install, so we name psycopg 3 here.
    Any other database (sqlite://, mysql://) is a mistake, so it fails loudly instead.
    """
    url = make_url(raw or os.environ.get("DATABASE_URL", DEFAULT_URL))
    # Some hosts still hand out the old postgres:// spelling.
    if url.get_backend_name() not in ("postgresql", "postgres"):
        raise ValueError(f"DATABASE_URL must be a PostgreSQL URL, not {url.get_backend_name()}://")
    return url.set(drivername="postgresql+psycopg")


# pool_pre_ping: test a pooled connection before use, so a database restart doesn't break the next request.
# connect_timeout=2 s keeps /health quick when the database is gone. Raise it if a remote host is slow to connect.
# hide_parameters: a database error's text leaves out the query's values, so a phone number never reaches the log.
engine = create_engine(database_url(), pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 2})
