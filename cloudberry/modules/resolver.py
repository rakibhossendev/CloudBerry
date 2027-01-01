"""Module resolution, scoped DI container wiring, and controller instantiation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..dependency.container import DIContainer
from ..exceptions.base import DuplicateControllerError, ModuleError
from .base import Module
from .registry import ModuleRegistry


@dataclass
class ModuleContext:
    """Runtime context for an initialized CloudBerry module."""

    module_cls: type[Module]
    module_instance: Module
    container: DIContainer
    exported_tokens: set[type[Any]]


class ModuleResolver:
    """Builds scoped DI containers and resolves controllers for registered modules."""

    def __init__(self, registry: ModuleRegistry) -> None:
        self._registry = registry
        self._contexts: dict[type[Module], ModuleContext] = {}
        self._controller_containers: dict[type[Any], DIContainer] = {}
        self._controller_instances: dict[type[Any], Any] = {}

    @property
    def controller_instances(self) -> dict[type[Any], Any]:
        return dict(self._controller_instances)

    def resolve_all(self) -> None:
        """Resolve all modules in topological order and instantiate their controllers."""
        ordered_modules = self._registry.topological_order()

        for module_cls in ordered_modules:
            if module_cls in self._contexts:
                continue
            self._initialize_module(module_cls)

    def get_controller_instance(self, controller_cls: type[Any]) -> Any | None:
        """Return the resolved controller instance if owned by a registered module."""
        return self._controller_instances.get(controller_cls)

    def get_module_context(self, module_cls: type[Module]) -> ModuleContext | None:
        """Return the ModuleContext for a module class."""
        return self._contexts.get(module_cls)

    def _initialize_module(self, module_cls: type[Module]) -> None:
        container = DIContainer(name=module_cls.__name__)

        # 1. Register this module's own providers
        own_providers: set[type[Any]] = set()
        for provider_cls in getattr(module_cls, "providers", []):
            container.register(provider_cls)
            own_providers.add(provider_cls)

        # 2. Import only exported providers from imported modules
        imported_exports: set[type[Any]] = set()
        for imported_cls in getattr(module_cls, "imports", []):
            imported_ctx = self._contexts[imported_cls]
            for token in imported_ctx.exported_tokens:
                container.import_provider(token, imported_ctx.container)
                imported_exports.add(token)

        # 3. Validate exports: must be in own_providers or re-exported from imports
        exports_list = list(getattr(module_cls, "exports", []))
        exported_tokens: set[type[Any]] = set()
        for export_token in exports_list:
            if export_token not in own_providers and export_token not in imported_exports:
                raise ModuleError(
                    f"{module_cls.__name__} exports {export_token.__name__}, "
                    "which is neither in its providers nor exported by an imported module"
                )
            exported_tokens.add(export_token)

        # 4. Instantiate the module and call on_init()
        module_instance = module_cls()
        on_init = getattr(module_instance, "on_init", None)
        if callable(on_init):
            on_init()

        self._contexts[module_cls] = ModuleContext(
            module_cls=module_cls,
            module_instance=module_instance,
            container=container,
            exported_tokens=exported_tokens,
        )

        # 5. Instantiate controllers owned by this module
        for controller_cls in getattr(module_cls, "controllers", []):
            if controller_cls in self._controller_containers:
                raise DuplicateControllerError(
                    f"Controller '{controller_cls.__name__}' is declared in multiple modules"
                )
            self._controller_containers[controller_cls] = container
            self._controller_instances[controller_cls] = container.instantiate(
                controller_cls
            )

    def destroy_all(self) -> None:
        """Tear down all modules and their DI containers in reverse order."""
        for ctx in reversed(list(self._contexts.values())):
            on_destroy = getattr(ctx.module_instance, "on_destroy", None)
            if callable(on_destroy):
                on_destroy()
            ctx.container.destroy()
        self._contexts.clear()
        self._controller_containers.clear()
        self._controller_instances.clear()
