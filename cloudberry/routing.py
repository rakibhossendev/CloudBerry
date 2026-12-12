from dataclasses import dataclass
from collections.abc import Callable

SUPPORTED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}


@dataclass(frozen=True)
class Route:
    method: str
    path: str
    handler: Callable


class Router:
    def __init__(self):
        self._routes: dict[tuple[str, str], Route] = {}  # need asked

    @property  # need asked
    def routes(self):
        return tuple(self._routes.values())

    def add_route(self, method: str, path: str, handler: Callable):
        method = method.upper()

        if method not in SUPPORTED_METHODS:
            raise ValueError(f"Unsupported method ${method}")
        if not path.startswith("/"):
            raise ValueError("Route must start with '/'")
        if "?" in path or "#" in path:
            raise ValueError("Invalid route path")
        if not callable(handler):
            raise TypeError("Handler must be callable")

        key = (method, path)

        if key in self._routes:
            raise ValueError(f"Route already registered: {key}")

        if key in self._routes:
            raise ValueError(f"Route already registered: {key}")
        
        self._routes[key] = Route(
            method=method,
            path=path,
            handler=handler
        )
    
    def resolve(self, method: str, path: str):
        route = self._routes.get((method.upper(), path))
        if route:
            return route.handler, []

        allowed_methods = sorted({
            item.method
            for item in self._routes.values()
            if item.path == path
        })

        return None, allowed_methods
    