"""Tests for Controllers, Router, nested routing, and HTTP methods."""

import pytest

from cloudberry import (
    CloudBerry,
    Controller,
    DuplicateRouteError,
    DuplicateRouterError,
    InvalidPrefixError,
    InvalidRouterError,
    Router,
    RoutingError,
    endpoint,
)


def test_endpoint_validation():
    with pytest.raises(RoutingError):
        endpoint("FETCH", "/x")

    with pytest.raises(RoutingError):
        endpoint("GET", "no-leading-slash")

    with pytest.raises(RoutingError):
        endpoint("GET", "/bad?query=1")

    with pytest.raises(RoutingError):
        endpoint("GET", "/bad#frag")


def test_all_http_methods_and_dynamic_params():
    class MethodsController(Controller):
        @endpoint("GET", "/")
        def get_all(self, request):
            return {"method": "GET"}

        @endpoint("POST", "/")
        def create(self, request):
            return {"method": "POST"}, 201

        @endpoint("PUT", "/<int:item_id>")
        def replace(self, request, item_id):
            return {"method": "PUT", "id": item_id, "type": type(item_id).__name__}

        @endpoint("PATCH", "/<int:item_id>")
        def patch(self, request, item_id):
            return {"method": "PATCH", "id": item_id}

        @endpoint("DELETE", "/<int:item_id>")
        def delete(self, request, item_id):
            return None

        @endpoint("GET", "/by-slug/{slug}")
        def by_slug(self, request, slug):
            return {"slug": slug, "from_req": request.path_params["slug"]}

    app = CloudBerry(__name__)
    router = Router(prefix="/items")
    router.add_controller(MethodsController)
    app.include_router(router)

    client = app.test_client()
    assert client.get("/items").get_json() == {"method": "GET"}
    assert client.post("/items").status_code == 201
    put_resp = client.put("/items/42")
    assert put_resp.get_json() == {"method": "PUT", "id": 42, "type": "int"}
    assert client.patch("/items/42").get_json() == {"method": "PATCH", "id": 42}
    assert client.delete("/items/42").status_code == 204
    assert client.get("/items/by-slug/hello").get_json() == {
        "slug": "hello",
        "from_req": "hello",
    }


def test_nested_routers_and_prefix_joining():
    class UserController(Controller):
        @endpoint("GET", "/")
        def list_users(self, request):
            return {"users": []}

        @endpoint("GET", "/<int:user_id>")
        def get_user(self, request, user_id):
            return {"id": user_id}

    users_router = Router(prefix="/users")
    users_router.add_controller(UserController)

    api_router = Router(prefix="/api/v1")
    api_router.include_router(users_router)

    app = CloudBerry(__name__)
    app.include_router(api_router)

    client = app.test_client()
    assert client.get("/api/v1/users").get_json() == {"users": []}
    assert client.get("/api/v1/users/7").get_json() == {"id": 7}


def test_duplicate_route_detection_is_atomic():
    class CtrlA(Controller):
        @endpoint("GET", "/ping")
        def ping_a(self, request):
            return {"from": "a"}

    class CtrlB(Controller):
        @endpoint("GET", "/unique")
        def unique(self, request):
            return {"from": "b"}

        @endpoint("GET", "/ping")
        def ping_b(self, request):
            return {"from": "b"}

    app = CloudBerry(__name__)
    r1 = Router()
    r1.add_controller(CtrlA)
    app.include_router(r1)

    r2 = Router()
    r2.add_controller(CtrlB)
    with pytest.raises(DuplicateRouteError):
        app.include_router(r2)

    client = app.test_client()
    # CtrlB's /unique was NOT registered because include_router is atomic
    assert client.get("/unique").status_code == 404
    assert client.get("/ping").get_json() == {"from": "a"}


def test_router_validation_errors():
    with pytest.raises(InvalidPrefixError):
        Router(prefix="api")

    with pytest.raises(InvalidPrefixError):
        Router(prefix="/api?x=1")

    with pytest.raises(InvalidRouterError):
        CloudBerry(__name__).include_router("not-a-router")  # type: ignore[arg-type]

    app = CloudBerry(__name__)
    router = Router(prefix="/x")
    app.include_router(router)
    with pytest.raises(DuplicateRouterError):
        app.include_router(router)


def test_404_and_405_responses():
    class OnlyGetController(Controller):
        @endpoint("GET", "/only-get")
        def get(self, request):
            return {"ok": True}

    app = CloudBerry(__name__)
    router = Router()
    router.add_controller(OnlyGetController)
    app.include_router(router)

    client = app.test_client()
    resp_404 = client.get("/does-not-exist")
    assert resp_404.status_code == 404
    assert resp_404.get_json()["status_code"] == 404

    resp_405 = client.post("/only-get")
    assert resp_405.status_code == 405
    assert "GET" in resp_405.headers.get("Allow", "")
