"""Module registration, validation, and dependency ordering."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from ..exceptions.base import (
    CircularModuleError,
    DuplicateModuleError,
    ModuleError,
)
from .base import Module


class ModuleRegistry:
    """Validates and topologically orders registered CloudBerry modules."""

    def __init__(self) -> None:
        self._explicit_modules: list[type[Module]] = []
        self._all_modules: dict[type[Module], None] = {}

    @property
    def modules(self) -> tuple[type[Module], ...]:
        return tuple(self._all_modules.keys())

    def register(self, module_cls: type[Module]) -> None:
        """Register a single Module subclass."""
        self._validate_module_class(module_cls)
        if module_cls in self._explicit_modules:
            raise DuplicateModuleError(
                f"Module '{module_cls.__name__}' is already registered"
            )
        self._explicit_modules.append(module_cls)
        self._discover_graph(module_cls, stack=[])

    def register_many(self, modules: Iterable[type[Module]]) -> None:
        """Register multiple Module subclasses."""
        if not isinstance(modules, Iterable) or isinstance(modules, (str, bytes)):
            raise ModuleError(
                "register_modules() expects an iterable of Module subclasses"
            )
        for module_cls in modules:
            self.register(module_cls)

    def topological_order(self) -> list[type[Module]]:
        """Return all registered modules in dependency order (imports first)."""
        visited: set[type[Module]] = set()
        visiting: list[type[Module]] = []
        ordered: list[type[Module]] = []

        def visit(mod: type[Module]) -> None:
            if mod in visited:
                return
            if mod in visiting:
                idx = visiting.index(mod)
                cycle = " -> ".join(m.__name__ for m in [*visiting[idx:], mod])
                raise CircularModuleError(
                    f"Circular module dependency detected: {cycle}"
                )
            visiting.append(mod)
            for imported in self._get_list_attr(mod, "imports"):
                self._validate_module_class(imported)
                visit(imported)
            visiting.pop()
            visited.add(mod)
            ordered.append(mod)

        for mod in self._all_modules:
            visit(mod)

        return ordered

    def _discover_graph(
        self,
        module_cls: type[Module],
        stack: list[type[Module]],
    ) -> None:
        if module_cls in stack:
            idx = stack.index(module_cls)
            cycle = " -> ".join(m.__name__ for m in [*stack[idx:], module_cls])
            raise CircularModuleError(
                f"Circular module dependency detected: {cycle}"
            )

        self._validate_module_attributes(module_cls)
        stack.append(module_cls)
        for imported in self._get_list_attr(module_cls, "imports"):
            self._validate_module_class(imported)
            self._discover_graph(imported, stack)
        stack.pop()

        self._all_modules[module_cls] = None

    @staticmethod
    def _validate_module_class(module_cls: Any) -> None:
        if not (isinstance(module_cls, type) and issubclass(module_cls, Module)):
            raise ModuleError(
                f"Expected a Module subclass, got {module_cls!r}"
            )
        if module_cls is Module:
            raise ModuleError("Cannot register the base Module class directly")

    @classmethod
    def _validate_module_attributes(cls, module_cls: type[Module]) -> None:
        for attr in ("imports", "controllers", "providers", "exports"):
            value = getattr(module_cls, attr, [])
            if not isinstance(value, (list, tuple, set)):
                raise ModuleError(
                    f"{module_cls.__name__}.{attr} must be a list, tuple, or set"
                )

    @staticmethod
    def _get_list_attr(module_cls: type[Module], attr: str) -> list[Any]:
        return list(getattr(module_cls, attr, []))
