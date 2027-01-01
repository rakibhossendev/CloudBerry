"""Modular Router for grouping controller routes and nested routers."""

from __future__ import annotations

from ..controllers.base import Controller, extract_controller_routes
from ..exceptions.base import (
    DuplicateRouteError,
    DuplicateRouterError,
    InvalidRouterError,
)
from .route import Route, join_paths, normalize_prefix, to_flask_path


class Router:
    """Groups controller routes under an optional URL prefix."""

    def __init__(self, prefix: str = "") -> None:
        self.prefix = normalize_prefix(prefix)
        self._routes: dict[tuple[str, str], Route] = {}
        self._included_routers: list[Router] = []

    @property
    def routes(self) -> tuple[Route, ...]:
        """Return an immutable tuple of all routes registered on this router."""
        return tuple(self._routes.values())

    def has_route(self, method: str, path: str) -> bool:
        """Return True if ``(method, path)`` is registered on this router."""
        return (method.upper(), path) in self._routes

    def add_controller(
        self,
        controller_cls: type[Controller],
        prefix: str = "",
    ) -> Router:
        """Register all ``@endpoint`` methods of a Controller onto this router."""
        ctrl_prefix = normalize_prefix(prefix)
        combined_prefix = join_paths(self.prefix, ctrl_prefix or "/") if ctrl_prefix else self.prefix

        route_metas = extract_controller_routes(controller_cls)
        planned: list[Route] = []
        seen: set[tuple[str, str]] = set()

        for meta in route_metas:
            full_path = join_paths(combined_prefix, meta.path)
            key = (meta.method, full_path)

            if key in seen or key in self._routes:
                raise DuplicateRouteError(
                    f"Duplicate route in router: {meta.method} {full_path}"
                )
            seen.add(key)
            planned.append(
                Route(
                    method=meta.method,
                    path=full_path,
                    flask_path=to_flask_path(full_path),
                    controller_cls=controller_cls,
                    handler_name=meta.handler_name,
                )
            )

        for route in planned:
            self._routes[(route.method, route.path)] = route

        return self

    def include_router(
        self,
        router: Router,
        prefix: str = "",
    ) -> Router:
        """Include a child Router into this router (nested routing)."""
        if not isinstance(router, Router):
            raise InvalidRouterError(
                f"include_router() expects a Router instance, got {type(router).__name__}"
            )
        if router is self:
            raise DuplicateRouterError("Cannot include a router into itself")
        if any(included is router for included in self._included_routers):
            raise DuplicateRouterError("Router already included in this parent router")

        extra_prefix = normalize_prefix(prefix)
        combined_prefix = (
            join_paths(self.prefix, extra_prefix) if extra_prefix else self.prefix
        )

        planned: list[Route] = []
        seen: set[tuple[str, str]] = set()

        for route in router.routes:
            full_path = join_paths(combined_prefix, route.path)
            key = (route.method, full_path)

            if key in seen or key in self._routes:
                raise DuplicateRouteError(
                    f"Duplicate route when including nested router: {route.method} {full_path}"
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
        return self
