"""Application-level route registry with atomic router inclusion."""

from __future__ import annotations

from ..exceptions.base import (
    DuplicateRouteError,
    DuplicateRouterError,
    InvalidRouterError,
)
from .route import Route, join_paths, normalize_prefix, to_flask_path
from .router import Router


class RouteRegistry:
    """Tracks all routes registered on a CloudBerry application."""

    def __init__(self) -> None:
        self._routes: dict[tuple[str, str], Route] = {}
        self._included_routers: list[Router] = []

    @property
    def routes(self) -> tuple[Route, ...]:
        return tuple(self._routes.values())

    def has_route(self, method: str, path: str) -> bool:
        return (method.upper(), path) in self._routes

    def include_router(self, router: Router, prefix: str = "") -> None:
        """Atomically validate and register all routes from a Router."""
        if not isinstance(router, Router):
            raise InvalidRouterError(
                f"include_router() expects a Router instance, got {type(router).__name__}"
            )

        normalized_prefix = normalize_prefix(prefix)

        if any(included is router for included in self._included_routers):
            raise DuplicateRouterError(
                f"Router already included on application (prefix={normalized_prefix!r})"
            )

        planned: list[Route] = []
        seen: set[tuple[str, str]] = set()

        for route in router.routes:
            full_path = join_paths(normalized_prefix, route.path)
            key = (route.method, full_path)

            if key in seen:
                raise DuplicateRouteError(
                    f"Duplicate route inside router: {route.method} {full_path}"
                )
            if key in self._routes:
                raise DuplicateRouteError(
                    f"Route already registered on application: {route.method} {full_path}"
                )
            seen.add(key)
            planned.append(
                Route(
                    method=route.method,
                    path=full_path,
                    flask_path=to_flask_path(full_path),
                    controller_cls=route.controller_cls,
                    handler_name=route.handler_name,
                )
            )

        for route in planned:
            self._routes[(route.method, route.path)] = route

        self._included_routers.append(router)
