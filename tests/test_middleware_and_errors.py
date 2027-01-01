"""Tests for Middleware execution order, short-circuiting, and error handling."""

import pytest

from cloudberry import (
    CloudBerry,
    Controller,
    Middleware,
    NotFoundError,
    Response,
    Router,
    endpoint,
)


def test_middleware_ordering_and_short_circuit():
    trace = []

    class FirstMiddleware(Middleware):
        def before_request(self, request):
            trace.append("before_1")

        def after_request(self, request, response):
            trace.append("after_1")
            response.headers["X-First"] = "1"
            return response

    class SecondMiddleware(Middleware):
        def before_request(self, request):
            trace.append("before_2")
            if request.header("X-Block") == "1":
                return Response.json({"error": "Blocked"}, status_code=403)

        def after_request(self, request, response):
            trace.append("after_2")
            response.headers["X-Second"] = "2"
            return response

    class DemoController(Controller):
        @endpoint("GET", "/demo")
        def demo(self, request):
            trace.append("handler")
            return {"ok": True}

    app = CloudBerry(__name__)
    app.add_middleware(FirstMiddleware)
    app.add_middleware(SecondMiddleware)
    router = Router()
    router.add_controller(DemoController)
    app.include_router(router)

    client = app.test_client()
    resp = client.get("/demo")
    assert resp.status_code == 200
    assert resp.headers["X-First"] == "1"
    assert resp.headers["X-Second"] == "2"
    assert trace == ["before_1", "before_2", "handler", "after_2", "after_1"]

    trace.clear()
    blocked = client.get("/demo", headers={"X-Block": "1"})
    assert blocked.status_code == 403
    assert blocked.get_json() == {"error": "Blocked"}
    assert "handler" not in trace


def test_centralized_error_handling_prod_vs_dev():
    class CustomDomainError(Exception):
        pass

    class ErrorController(Controller):
        @endpoint("GET", "/not-found")
        def missing(self, request):
            raise NotFoundError("Item 99 not found")

        @endpoint("GET", "/crash")
        def crash(self, request):
            raise RuntimeError("secret-db-password-leak")

        @endpoint("GET", "/custom")
        def custom(self, request):
            raise CustomDomainError("domain rule failed")

    # Production mode: never leaks internal exception details
    prod_app = CloudBerry(__name__, debug=False)
    prod_router = Router()
    prod_router.add_controller(ErrorController)
    prod_app.include_router(prod_router)
    prod_app.add_exception_handler(
        CustomDomainError,
        lambda exc: ({"error": str(exc)}, 422),
    )

    prod_client = prod_app.test_client()
    assert prod_client.get("/not-found").status_code == 404
    crash_prod = prod_client.get("/crash")
    assert crash_prod.status_code == 500
    assert "secret-db-password-leak" not in crash_prod.get_data(as_text=True)

    custom_resp = prod_client.get("/custom")
    assert custom_resp.status_code == 422
    assert custom_resp.get_json() == {"error": "domain rule failed"}

    # Development mode: includes debugging detail
    dev_app = CloudBerry(__name__, debug=True)
    dev_router = Router()
    dev_router.add_controller(ErrorController)
    dev_app.include_router(dev_router)

    dev_client = dev_app.test_client()
    crash_dev = dev_client.get("/crash")
    assert crash_dev.status_code == 500
    body = crash_dev.get_json()
    assert body["exception_type"] == "RuntimeError"
    assert "secret-db-password-leak" in body["detail"]
