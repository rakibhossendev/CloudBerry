"""Provider definitions, scopes, and Service base class."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Scope(str, Enum):
    """Lifecycle scope for dependency injection providers."""

    SINGLETON = "singleton"
    REQUEST = "request"
    TRANSIENT = "transient"


class Service:
    """Base class for injectable CloudBerry services.

    Subclasses default to ``Scope.SINGLETON``. Override ``scope`` on the
    subclass to change its lifecycle (e.g. ``scope = Scope.REQUEST``).
    """

    scope: Scope = Scope.SINGLETON

    def on_init(self) -> None:
        """Optional hook called after the service is instantiated."""

    def on_destroy(self) -> None:
        """Optional hook called when the application shuts down."""


@dataclass
class ProviderDefinition:
    """Internal metadata for a registered DI provider."""

    token: type[Any]
    implementation: type[Any] | Callable[..., Any]
    scope: Scope = Scope.SINGLETON
    source_container: Any = field(default=None, repr=False)


def to_snake_case(name: str) -> str:
    """Convert CamelCase class names to snake_case parameter names."""
    step1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", step1).lower()
