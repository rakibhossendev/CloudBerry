"""Endpoint decorator and route metadata for CloudBerry controllers."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

from ..exceptions.base import RoutingError

SUPPORTED_METHODS: frozenset[str] = frozenset(
    {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
)

F = TypeVar("F", bound=Callable[..., object])


@dataclass(frozen=True)
class RouteMetadata:
    """Metadata attached to a controller method by ``@endpoint``."""

    method: str
    path: str
    handler_name: str


def validate_http_method(method: str) -> str:
    """Validate and normalize an HTTP method name."""
    if not isinstance(method, str):
        raise RoutingError(
            f"HTTP method must be a string, got {type(method).__name__}"
        )
    normalized = method.strip().upper()
    if normalized not in SUPPORTED_METHODS:
        raise RoutingError(
            f"Unsupported HTTP method: {method!r}. "
            f"Supported methods: {', '.join(sorted(SUPPORTED_METHODS))}"
        )
    return normalized


def validate_route_path(path: str) -> str:
    """Validate a route path string."""
    if not isinstance(path, str):
        raise RoutingError(
            f"Route path must be a string, got {type(path).__name__}"
        )
    if not path.startswith("/"):
        raise RoutingError(f"Route path must start with '/': {path!r}")
    if "?" in path or "#" in path:
        raise RoutingError(
            f"Route path must not contain '?' or '#': {path!r}"
        )
    return path


def endpoint(method: str, path: str = "/") -> Callable[[F], F]:
    """Declare an HTTP endpoint on a Controller method.

    Example::

        class UserController(Controller):
            @endpoint("GET", "/")
            def list_users(self, request):
                return []
    """
    normalized_method = validate_http_method(method)
    validated_path = validate_route_path(path)

    def decorator(func: F) -> F:
        if not callable(func):
            raise TypeError(
                f"@endpoint target must be callable, got {type(func).__name__}"
            )
        routes = list(getattr(func, "_cloudberry_routes", []))
        routes.append(
            RouteMetadata(
                method=normalized_method,
                path=validated_path,
                handler_name=func.__name__,
            )
        )
        setattr(func, "_cloudberry_routes", routes)
        return func

    return decorator
