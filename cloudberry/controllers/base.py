"""Base Controller class and route discovery utilities."""

from __future__ import annotations

from typing import Any

from ..exceptions.base import RoutingError
from .decorators import RouteMetadata


class Controller:
    """Base class for all object-oriented HTTP controllers in CloudBerry."""

    def on_init(self) -> None:
        """Optional hook called after the controller is instantiated."""

    def on_destroy(self) -> None:
        """Optional hook called during application shutdown."""


def validate_controller_class(controller_cls: Any) -> type[Controller]:
    """Validate that an object is a concrete Controller subclass."""
    if not (isinstance(controller_cls, type) and issubclass(controller_cls, Controller)):
        raise RoutingError(
            f"Expected a Controller subclass, got {controller_cls!r}"
        )
    if controller_cls is Controller:
        raise RoutingError("Cannot register the base Controller class directly")
    return controller_cls


def extract_controller_routes(controller_cls: type[Controller]) -> list[RouteMetadata]:
    """Discover all ``@endpoint``-decorated methods on a Controller subclass."""
    validate_controller_class(controller_cls)
    discovered: list[RouteMetadata] = []
    seen_methods: set[str] = set()

    for cls in controller_cls.__mro__:
        if cls in (Controller, object):
            continue
        for attr_name, attr_value in cls.__dict__.items():
            if attr_name in seen_methods:
                continue
            routes = getattr(attr_value, "_cloudberry_routes", None)
            if routes:
                seen_methods.add(attr_name)
                discovered.extend(routes)

    return discovered
