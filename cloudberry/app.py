import logging
from .routing import (
    Router,
    DuplicateRouteError,
    DuplicateRouterError,
    InvalidPrefixError,
    InvalidRouterError,
)
from .server import CloudBerryServer


class CloudBerry:
    def __init__(self, max_body_size: int = 1_048_576):
        if max_body_size <= 0:
            raise ValueError("max_body_size must be greater than zero")

        self.router = Router()
        self.max_body_size = max_body_size
        self.logger = logging.getLogger("cloudberry")
        self._included_routers = []

    def endpoint(self, method: str, route: str):
        def decorator(handler):
            self.router.add_route(method, route, handler)
            return handler

        return decorator

    # Include a Router into this app, joining prefix with every route path
    def include_router(self, router, prefix: str = "/"):
        # 1. Validate the router object
        if not isinstance(router, Router):
            raise InvalidRouterError(
                "include_router() expects a Router instance, "
                f"got {type(router).__name__}"
            )

        # 2. Validate the prefix
        if not isinstance(prefix, str):
            raise InvalidPrefixError(
                f"prefix must be a string, got {type(prefix).__name__}"
            )

        if not prefix:
            prefix = "/"

        if not prefix.startswith("/"):
            raise InvalidPrefixError(f"prefix must start with '/': {prefix!r}")

        if "?" in prefix or "#" in prefix:
            raise InvalidPrefixError(
                f"prefix must not contain '?' or '#': {prefix!r}"
            )

        # Normalize: "/users/" and "/users" behave the same
        prefix = prefix.rstrip("/")

        # 3. The same router can only be included once (any prefix)
        if any(included is router for included in self._included_routers):
            raise DuplicateRouterError(
                f"Router already included with prefix {prefix!r}"
            )

        # 4. Plan every full path BEFORE registering anything,
        #    so a failed include never leaves the app half-updated
        planned = [
            (route.method, prefix + route.path, route.handler)
            for route in router.routes
        ]

        seen = set()
        for method, full_path, _ in planned:
            key = (method, full_path)

            if key in seen:
                raise DuplicateRouteError(
                    f"Duplicate route inside router: {method} {full_path}"
                )

            if self.router.has_route(method, full_path):
                raise DuplicateRouteError(
                    f"Route already registered on app: {method} {full_path}"
                )

            seen.add(key)

        # 5. All checks passed - register
        for method, full_path, handler in planned:
            self.router.add_route(method, full_path, handler)

        self._included_routers.append(router)

    def run(self, host: str = "127.0.0.1", port: int = 8000):
        server = CloudBerryServer(self, host=host, port=port)
        server.start()
