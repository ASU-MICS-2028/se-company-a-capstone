"""The Twɛn API. Each route matches an operation in docs/architecture/openapi.yaml."""

import logging
from http import HTTPStatus

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from app import staff_api, web_api
from app.db import engine
from app.queue import ApiError

log = logging.getLogger(__name__)
app = FastAPI(title="Twɛn Queue API")
app.include_router(staff_api.router)
app.include_router(web_api.router)


@app.exception_handler(ApiError)
def api_error(request: Request, exc: ApiError):
    response = staff_api.respond(exc.status, exc.body)
    response.headers.update(exc.headers)  # Retry-After on a 429
    if exc.status == 401:
        response.headers["WWW-Authenticate"] = "Bearer"
    return response


@app.exception_handler(Exception)
def server_error(request: Request, exc: Exception):
    """Anything unexpected (a database error, ticket 1000 of the day) still answers in problem+json.
    The details go to the log, never to the client."""
    log.error("unhandled error on %s %s", request.method, request.scope.get("route").path
              if request.scope.get("route") else "?", exc_info=exc)
    return staff_api.respond(500, ApiError(500, "Internal error").body)


@app.exception_handler(HTTPException)
def framework_error(request: Request, exc: HTTPException):
    """The framework's own errors (an unknown route, a method the route doesn't take) in problem+json too."""
    response = staff_api.respond(exc.status_code, ApiError(exc.status_code, HTTPStatus(exc.status_code).phrase).body)
    response.headers.update(exc.headers or {})
    return response


@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, exc: RequestValidationError):
    """The contract sends every error as application/problem+json, FastAPI's own 422 included."""
    detail = "; ".join(f"{'.'.join(str(part) for part in e['loc'])}: {e['msg']}" for e in exc.errors())
    return staff_api.respond(422, ApiError(422, "Validation failed", detail).body)


@app.get("/health", operation_id="getHealth")
def get_health(response: Response):
    """Liveness and database check.

    The process answers, so status is always "ok". If the database can't run `select 1`,
    the answer is 503 with database "down", so monitoring can tell the two apart.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("select 1"))
    except SQLAlchemyError as exc:
        log.warning("health check: database unreachable: %s", exc)
        response.status_code = 503
        return {"status": "ok", "database": "down"}
    return {"status": "ok", "database": "ok"}
