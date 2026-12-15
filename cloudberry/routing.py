
from dataclasses import dataclass
from collections.abc import Callable

SUPPORTED_METHODS = {"GET", "POST", "PUT", "PATCH","DELETE", "HEAD", "OPTIONS"}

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
            raise ValueError(f"Unsupported method: {method}")

        if not path.startswith("/"):
            raise ValueError("Route must start with '/'")

        if "?" in path or "#" in path:
            raise ValueError("Invalid route path")

        if not callable(handler):
            raise TypeError("Handler must be callable")

        key = (method, path)

        if key in self._routes:
            raise ValueError(f"Route already registered: {key}")

        self._routes[key] = Route(
            method=method,
            path=path,
            handler=handler
        )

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

    # Add Router features