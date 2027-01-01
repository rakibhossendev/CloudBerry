"""Tests for Request and Response abstractions."""

import pytest

from cloudberry import (
    CloudBerry,
    Controller,
    Response,
    ResponseError,
    Router,
    endpoint,
)


class HttpInspectController(Controller):
    @endpoint("POST", "/inspect")
    def inspect(self, request):
        return {
            "method": request.method,
            "path": request.path,
            "query": request.query("q", "default"),
            "header": request.header("X-Custom"),
            "cookie": request.cookies.get("session"),
            "json": request.json,
        }

    @endpoint("GET", "/responses/html")
    def html_resp(self, request):
        return Response.html("<h1>Hi</h1>")

    @endpoint("GET", "/responses/cookie")
    def cookie_resp(self, request):
        resp = Response.json({"ok": True})
        resp.set_cookie("token", "abc", httponly=True)
        return resp

    @endpoint("GET", "/responses/redirect")
    def redirect_resp(self, request):
        return Response.redirect("/responses/html")

    @endpoint("GET", "/responses/tuple")
    def tuple_resp(self, request):
        return {"created": True}, 201, {"X-Created": "1"}

    @endpoint("GET", "/responses/bad")
    def bad_resp(self, request):
        return object()


def test_request_abstraction_and_invalid_json():
    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(HttpInspectController)
    app.include_router(router)
    client = app.test_client()

    client.set_cookie("session", "xyz")
    resp = client.post(
        "/inspect?q=hello",
        json={"name": "Rakib"},
        headers={"X-Custom": "val"},
    )
    assert resp.status_code == 200
    assert resp.get_json() == {
        "method": "POST",
        "path": "/inspect",
        "query": "hello",
        "header": "val",
        "cookie": "xyz",
        "json": {"name": "Rakib"},
    }

    bad_json = client.post(
        "/inspect",
        data=b"{not valid json",
        content_type="application/json",
    )
    assert bad_json.status_code == 400
    assert "JSON" in bad_json.get_json()["error"]


def test_response_factories_and_conversion():
    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(HttpInspectController)
    app.include_router(router)
    client = app.test_client()

    html = client.get("/responses/html")
    assert html.status_code == 200
    assert "text/html" in html.content_type
    assert html.data == b"<h1>Hi</h1>"

    cookie = client.get("/responses/cookie")
    assert cookie.status_code == 200
    assert "token=abc" in cookie.headers.get("Set-Cookie", "")

    redir = client.get("/responses/redirect")
    assert redir.status_code == 302
    assert redir.headers["Location"].endswith("/responses/html")

    tup = client.get("/responses/tuple")
    assert tup.status_code == 201
    assert tup.headers["X-Created"] == "1"
    assert tup.get_json() == {"created": True}

    bad = client.get("/responses/bad")
    assert bad.status_code == 500
    assert bad.get_json() == {"error": "Internal server error", "status_code": 500}


def test_response_from_result_unit_cases():
    assert Response.from_result({"a": 1}).status_code == 200
    assert Response.from_result([1, 2]).status_code == 200
    assert Response.from_result("ok").status_code == 200
    assert Response.from_result(b"raw").status_code == 200
    assert Response.from_result(None).status_code == 204

    with pytest.raises(ResponseError):
        Response.from_result(12345)

    with pytest.raises(ResponseError):
        Response.from_result((1, 2, 3, 4))
