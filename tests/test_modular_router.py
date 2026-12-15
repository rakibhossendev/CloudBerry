import unittest

from cloudberry import (
    CloudBerry,
    Router,
    Response,
    DuplicateRouteError,
    DuplicateRouterError,
    InvalidPrefixError,
    InvalidRouterError,
    RoutingError,
)
from cloudberry.routing import SUPPORTED_METHODS
from Test.register import register_routes


# --- Validation ---------------------------------------------------------

class ValidationTests(unittest.TestCase):
    def test_unsupported_http_method(self):
        router = Router()
        with self.assertRaises(RoutingError):

            @router.endpoint("FETCH", "/x")
            def handler(request):
                return None

    def test_non_string_method_rejected(self):
        with self.assertRaises((RoutingError, AttributeError)):
            Router().add_route(None, "/x", lambda r: None)

    def test_lowercase_method_is_normalized(self):
        router = Router()
        router.endpoint("get", "/x")(lambda r: None)
        self.assertEqual(router.routes[0].method, "GET")

    def test_path_must_start_with_slash(self):
        router = Router()
        with self.assertRaises(RoutingError):

            @router.endpoint("GET", "users")
            def handler(request):
                return None

    def test_path_rejects_query_and_hash(self):
        router = Router()
        for bad in ("/x?y=1", "/x#frag"):
            with self.assertRaises(RoutingError):

                @router.endpoint("GET", bad)
                def handler(request):
                    return None

    def test_handler_must_be_callable(self):
        with self.assertRaises(TypeError):
            Router().add_route("GET", "/x", "not callable")

    def test_include_router_rejects_non_router(self):
        with self.assertRaises(InvalidRouterError):
            CloudBerry().include_router(object(), prefix="/x")

    def test_prefix_must_start_with_slash(self):
        with self.assertRaises(InvalidPrefixError):
            CloudBerry().include_router(Router(), prefix="api")

    def test_prefix_rejects_query_and_hash(self):
        for bad in ("/a?b", "/a#b"):
            with self.assertRaises(InvalidPrefixError):
                CloudBerry().include_router(Router(), prefix=bad)

    def test_prefix_must_be_string(self):
        with self.assertRaises(InvalidPrefixError):
            CloudBerry().include_router(Router(), prefix=123)

    def test_empty_prefix_is_allowed(self):
        app = CloudBerry()
        router = Router()
        router.endpoint("GET", "/")(lambda req: "ok")
        app.include_router(router, prefix="")
        self.assertTrue(app.router.has_route("GET", "/"))

    def test_invalid_router_is_still_a_type_error(self):
        # InvalidRouterError subclasses TypeError for backward compatibility
        with self.assertRaises(TypeError):
            CloudBerry().include_router("not a router")

    def test_duplicate_route_is_still_a_value_error(self):
        # DuplicateRouteError subclasses ValueError for backward compatibility
        router = Router()
        router.endpoint("GET", "/a")(lambda r: 1)
        with self.assertRaises(ValueError):
            router.endpoint("GET", "/a")(lambda r: 2)


# --- Duplicate routes ---------------------------------------------------

class DuplicateTests(unittest.TestCase):
    def test_duplicate_route_in_same_router(self):
        router = Router()
        router.endpoint("GET", "/a")(lambda req: 1)
        with self.assertRaises(DuplicateRouteError):
            router.endpoint("GET", "/a")(lambda req: 2)

    def test_same_path_different_method_is_allowed(self):
        router = Router()
        router.endpoint("GET", "/a")(lambda req: 1)
        router.endpoint("POST", "/a")(lambda req: 2)
        self.assertEqual(len(router.routes), 2)

    def test_router_route_colliding_with_app_endpoint(self):
        app = CloudBerry()

        @app.endpoint("GET", "/users")
        def existing(request):
            return "app"

        router = Router()
        router.endpoint("GET", "/users")(lambda req: "router")

        with self.assertRaises(DuplicateRouteError):
            app.include_router(router, prefix="")

        # Atomic: the failed inclusion registered nothing
        handler, _ = app.router.resolve("GET", "/users")
        self.assertEqual(handler(request=None), "app")
        self.assertEqual(len(router.routes), 1)  # source router untouched

    def test_prefix_causes_collision(self):
        app = CloudBerry()

        @app.endpoint("GET", "/users/list")
        def existing(request):
            return "app"

        router = Router()
        router.endpoint("GET", "/list")(lambda req: "router")

        with self.assertRaises(DuplicateRouteError):
            app.include_router(router, prefix="/users")

        # The app's original handler is still the one registered
        handler, _ = app.router.resolve("GET", "/users/list")
        self.assertEqual(handler(request=None), "app")

    def test_two_routers_with_colliding_routes(self):
        app = CloudBerry()
        router_a, router_b = Router(), Router()
        router_a.endpoint("GET", "/x")(lambda req: 1)
        router_b.endpoint("GET", "/x")(lambda req: 2)

        app.include_router(router_a, prefix="/a")
        with self.assertRaises(DuplicateRouteError):
            app.include_router(router_b, prefix="/a")

    def test_included_routes_are_registered_on_app(self):
        app = CloudBerry()
        router = Router()
        router.endpoint("GET", "/x")(lambda req: 1)
        app.include_router(router, prefix="/a")
        self.assertTrue(app.router.has_route("GET", "/a/x"))
        self.assertEqual(len(app.router.routes), 1)

    def test_same_router_included_twice_strict(self):
        for prefix in ("/a", "/b"):
            app = CloudBerry()
            router = Router()
            router.endpoint("GET", "/x")(lambda req: 1)
            app.include_router(router, prefix="/a")
            with self.assertRaises(DuplicateRouterError):
                app.include_router(router, prefix=prefix)


# --- Prefix handling ----------------------------------------------------

class PrefixTests(unittest.TestCase):
    def _app_with_root_route(self, prefix):
        app = CloudBerry()
        router = Router()
        router.endpoint("GET", "/")(lambda req: "root")
        app.include_router(router, prefix=prefix)
        return app

    def test_prefix_joins_with_root_route(self):
        app = self._app_with_root_route("/users")
        self.assertIsNotNone(app.router.resolve("GET", "/users")[0])
        self.assertIsNone(app.router.resolve("GET", "/")[0])

    def test_trailing_slash_prefix_normalized(self):
        app = self._app_with_root_route("/users/")
        self.assertIsNotNone(app.router.resolve("GET", "/users")[0])

    def test_root_prefix_keeps_root_path(self):
        app = self._app_with_root_route("/")
        self.assertIsNotNone(app.router.resolve("GET", "/")[0])

    def test_prefix_with_nested_path(self):
        app = CloudBerry()
        router = Router()
        router.endpoint("POST", "/items")(lambda req: {"ok": True})
        app.include_router(router, prefix="/api/v1")

        handler, params = app.router.resolve("POST", "/api/v1/items")
        self.assertIsNotNone(handler)
        self.assertEqual(params, {})

    def test_dynamic_route_under_prefix(self):
        app = CloudBerry()
        router = Router()
        router.endpoint("GET", "/students/{id}")(lambda req: req.path_params)
        app.include_router(router, prefix="/api/v1")

        handler, params = app.router.resolve("GET", "/api/v1/students/42")
        self.assertIsNotNone(handler)
        self.assertEqual(params, {"id": "42"})

    def test_unmatched_path_returns_404(self):
        app = CloudBerry()
        router = Router()
        router.endpoint("GET", "/x")(lambda req: 1)
        app.include_router(router, prefix="/p")
        self.assertEqual(app.router.resolve("GET", "/nope"), (None, []))

    def test_wrong_method_under_prefix_returns_405(self):
        app = CloudBerry()
        router = Router()
        router.endpoint("GET", "/x")(lambda req: 1)
        app.include_router(router, prefix="/p")

        handler, allowed = app.router.resolve("POST", "/p/x")
        self.assertIsNone(handler)
        self.assertEqual(allowed, ["GET"])


# --- Inclusion styles ---------------------------------------------------

class InclusionStyleTests(unittest.TestCase):
    def test_direct_inclusion_in_app_module(self):
        app = CloudBerry()
        router = Router()

        @router.endpoint("GET", "/")
        def home(request):
            return {"message": "Hello"}

        @router.endpoint("POST", "/")
        def create_user(request):
            return {"message": "User created"}

        app.include_router(router, prefix="/users")

        get_handler, _ = app.router.resolve("GET", "/users")
        post_handler, _ = app.router.resolve("POST", "/users")
        self.assertIsNotNone(get_handler)
        self.assertIsNotNone(post_handler)
        self.assertEqual(get_handler(None), {"message": "Hello"})

    def test_register_py_inclusion(self):
        app = CloudBerry()
        register_routes(app)

        handler, _ = app.router.resolve("GET", "/api/v1/students")
        self.assertIsNotNone(handler)

    def test_example_app_builds_without_error(self):
        from Test.app import app as example_app

        self.assertIsNotNone(example_app.router.resolve("GET", "/health/status")[0])
        self.assertIsNotNone(
            example_app.router.resolve("GET", "/api/v1/students")[0]
        )


# --- Existing behavior still works -------------------------------------

class ExistingBehaviorTests(unittest.TestCase):
    """Regression: everything that worked before still works."""

    def test_app_endpoint_still_works(self):
        app = CloudBerry()

        @app.endpoint("GET", "/hello")
        def hello(request):
            return {"message": "Hello"}

        handler, params = app.router.resolve("GET", "/hello")
        self.assertEqual(params, {})
        self.assertEqual(handler(None), {"message": "Hello"})

    def test_add_route_still_works(self):
        app = CloudBerry()
        app.router.add_route("GET", "/plain", lambda r: "plain")
        handler, _ = app.router.resolve("GET", "/plain")
        self.assertEqual(handler(None), "plain")

    def test_all_supported_methods_still_work(self):
        app = CloudBerry()

        for method in SUPPORTED_METHODS:

            @app.endpoint(method, f"/m-{method.lower()}")
            def handler(request, m=method):
                return m

        for method in SUPPORTED_METHODS:
            resolved, _ = app.router.resolve(method, f"/m-{method.lower()}")
            self.assertIsNotNone(resolved, method)

    def test_dynamic_routing_still_works(self):
        app = CloudBerry()

        @app.endpoint("GET", "/student/{id}")
        def student(request):
            return request.path_params

        _, params = app.router.resolve("GET", "/student/7")
        self.assertEqual(params, {"id": "7"})

    def test_multiple_dynamic_params_still_work(self):
        app = CloudBerry()

        @app.endpoint("GET", "/students/{student_id}/courses/{course_id}")
        def course(request):
            return request.path_params

        _, params = app.router.resolve("GET", "/students/101/courses/5")
        self.assertEqual(params, {"student_id": "101", "course_id": "5"})

    def test_404_behavior_unchanged(self):
        app = CloudBerry()

        @app.endpoint("GET", "/only")
        def only(request):
            return "ok"

        self.assertEqual(app.router.resolve("GET", "/missing"), (None, []))

    def test_405_behavior_unchanged(self):
        app = CloudBerry()

        @app.endpoint("GET", "/only-get")
        def only_get(request):
            return "ok"

        handler, allowed = app.router.resolve("POST", "/only-get")
        self.assertIsNone(handler)
        self.assertEqual(allowed, ["GET"])

    def test_response_from_result_unchanged(self):
        self.assertEqual(Response.from_result({"a": 1}).status_code, 200)
        self.assertEqual(Response.from_result(None).status_code, 204)
        self.assertEqual(Response.from_result("hi").status_code, 200)


if __name__ == "__main__":
    unittest.main()
