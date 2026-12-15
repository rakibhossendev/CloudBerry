
from dataclasses import dataclass
from collections.abc import Callable

SUPPORTED_METHODS = {"GET", "POST", "PUT", "PATCH","DELETE", "HEAD", "OPTIONS"}

# --- Routing exceptions ---
# They subclass ValueError/TypeError so existing except-clauses keep working.

class RoutingError(ValueError):
    """Base class for CloudBerry routing errors."""


class DuplicateRouteError(RoutingError):
    """Raised when a route is already registered."""


class InvalidPrefixError(RoutingError):
    """Raised when a router prefix is invalid."""


class InvalidRouterError(TypeError):
    """Raised when a non-Router object is passed where a Router is required."""


class DuplicateRouterError(RoutingError):
    """Raised when the same Router is included into an app more than once."""


@dataclass(frozen=True)
class Route:
    method: str
    path: str
    handler: Callable


class Router:
    def __init__(self):
        self._routes: dict[tuple[str, str], Route] = {}

    @property
    def routes(self):
        return tuple(self._routes.values())

    def add_route(self, method: str, path: str, handler: Callable):
        method = method.upper()

        if method not in SUPPORTED_METHODS:
            raise RoutingError(
                f"Unsupported HTTP method: {method!r}. "
                f"Supported methods: {', '.join(sorted(SUPPORTED_METHODS))}"
            )

        if not path.startswith("/"):
            raise RoutingError(f"Route path must start with '/': {path!r}")

        if "?" in path or "#" in path:
            raise RoutingError(f"Route path must not contain '?' or '#': {path!r}")

        if not callable(handler):
            raise TypeError(
                f"Handler must be callable, got {type(handler).__name__}"
            )

        key = (method, path)

        if key in self._routes:
            raise DuplicateRouteError(
                f"Route already registered: {method} {path}"
            )

        self._routes[key] = Route(
            method=method,
            path=path,
            handler=handler
        )

    def has_route(self, method: str, path: str) -> bool:
        return (method.upper(), path) in self._routes

    # Register a handler with the decorator syntax:
    #   @router.endpoint("GET", "/path")
    #   def handler(request): ...
    def endpoint(self, method: str, path: str):
        def decorator(handler):
            self.add_route(method, path, handler)
            return handler

        return decorator

    def match_path(self, route_path: str, request_path: str):
        route_parts = route_path.strip("/").split("/")
        request_parts = request_path.strip("/").split("/")

        if len(route_parts) != len(request_parts):
            return None

        params = {}

        for route_part, request_part in zip(route_parts, request_parts):

            if (route_part.startswith("{") and route_part.endswith("}")):
                param_name = route_part[1:-1]

                if not param_name:
                    return None

                if param_name in params:
                    return None

                if not request_part:
                    return None

                params[param_name] = request_part

            elif route_part != request_part:
                return None

        return params

    def resolve(self, method: str, path: str):
        method = method.upper()
        allowed_methods = []

        for route in self._routes.values():
            params = self.match_path(route.path, path)
            if params is None:
                continue

            allowed_methods.append(route.method)
            if route.method == method:
                return route.handler, params

        return None, sorted(set(allowed_methods))
