"""Base Module class for organizing controllers and providers."""

from __future__ import annotations

from typing import Any


class Module:
    """Base class for CloudBerry application modules.

    Subclasses declare their dependencies and exports using class attributes:

    - ``imports``: other ``Module`` subclasses whose exported providers are needed.
    - ``controllers``: ``Controller`` subclasses belonging to this module.
    - ``providers``: service/provider classes owned by this module.
    - ``exports``: subset of ``providers`` (or re-exported imports) made visible
      to modules that import this module.
    """

    imports: list[type[Module]] = []
    controllers: list[type[Any]] = []
    providers: list[type[Any]] = []
    exports: list[type[Any]] = []

    def on_init(self) -> None:
        """Optional hook called when the module is initialized."""

    def on_destroy(self) -> None:
        """Optional hook called when the application shuts down."""
