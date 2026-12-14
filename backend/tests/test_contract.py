"""Contract drift: the app must not serve a route that docs/architecture/openapi.yaml doesn't list.

Only this direction is checked. Routes in the contract that aren't built yet are fine until #8 is done.
"""

from pathlib import Path

import yaml
from fastapi.routing import APIRoute

from app.main import app

CONTRACT = Path(__file__).resolve().parents[2] / "docs" / "architecture" / "openapi.yaml"
HTTP_METHODS = {"get", "put", "post", "delete", "patch", "head", "options", "trace"}


def api_routes(routes):
    """Every APIRoute, including those inside included routers. FastAPI 0.165 wraps each included router, so
    `app.routes` alone holds only /health (#116)."""
    for route in routes:
        if isinstance(route, APIRoute):
            yield route
        elif hasattr(route, "original_router"):
            yield from api_routes(route.original_router.routes)


def test_app_serves_only_routes_the_contract_lists():
    paths = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))["paths"]
    listed = {(method.upper(), path) for path, item in paths.items() for method in item if method in HTTP_METHODS}
    # Our routes are APIRoutes. FastAPI's own /docs, /redoc and /openapi.json are plain routes, so they're skipped.
    # A route hidden from FastAPI's docs (include_in_schema=False) is still an APIRoute, so it is still checked.
    served = {(method, route.path) for route in api_routes(app.routes) for method in route.methods}
    documented = {(method.upper(), path) for path, item in app.openapi()["paths"].items() for method in item}
    # If the walk above goes blind again (a FastAPI upgrade), this fails instead of the test passing on nothing.
    assert documented <= served, "The test no longer sees the routers' routes"
    assert served - listed == set(), "The app serves routes that openapi.yaml doesn't list"
