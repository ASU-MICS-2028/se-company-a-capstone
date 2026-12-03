"""The one database engine, shared by the API and by Alembic."""

import os

from sqlalchemy import create_engine, event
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
# hide_parameters: SQLAlchemy leaves the query's values out of a database error's text. PostgreSQL's own message can
# still hold them, so hide_row_values below rewrites that part.
engine = create_engine(database_url(), pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 2})


@event.listens_for(engine, "handle_error")
def hide_row_values(context):
    """Take patients' data out of every database error, before anything can print it.

    PostgreSQL adds lines like `DETAIL: Failing row contains (..., +233244000111, ...)`. Our log, uvicorn's log and a
    worker's log all print the error's text, so it is cleaned here, once, and not in each of them. For refused data
    (SQLSTATE classes 22 and 23) even the first line can quote a value, so only the code and the rule's name stay.
    Code that needs more reads `exc.orig.diag`, which is unchanged.
    """
    original = context.original_exception
    diag = getattr(original, "diag", None)
    if diag is None or not diag.sqlstate:
        return  # not an answer from PostgreSQL (the connection failed, say), so it holds no row
    if diag.sqlstate[:2] in ("22", "23"):
        safe = f"SQLSTATE {diag.sqlstate}, table {diag.table_name}, constraint {diag.constraint_name}"
    else:
        safe = f"SQLSTATE {diag.sqlstate}, {diag.message_primary}"
    original.args = (safe,)
    if context.sqlalchemy_exception is not None:  # it copied the old text when it was made
        context.sqlalchemy_exception.args = (f"({type(original).__module__}.{type(original).__name__}) {safe}",)
