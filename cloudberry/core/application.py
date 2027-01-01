"""Main CloudBerry application class."""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from typing import Any

from ..controllers.base import validate_controller_class
from ..dependency.container import DIContainer
from ..exceptions.handlers import ExceptionHandler, ExceptionHandlerRegistry
from ..integrations.flask import FlaskAdapter
from ..middleware.base import Middleware
from ..middleware.manager import MiddlewareManager
from ..modules.base import Module
from ..modules.registry import ModuleRegistry
from ..modules.resolver import ModuleResolver
from ..routing.registry import RouteRegistry
from ..routing.router import Router
from .config import CloudBerryConfig
from .lifecycle import LifecycleHook, LifecycleManager


class CloudBerry:
    """Modular, object-oriented Python backend framework built on Flask."""

    def __init__(
        self,
        import_name: str = "cloudberry",
        config: CloudBerryConfig | dict[str, Any] | None = None,
        debug: bool | None = None,
        testing: bool | None = None,
        template_folder: str | None = "templates",
        static_folder: str | None = "static",
    ) -> None:
        if isinstance(config, CloudBerryConfig):
            resolved_config = config
        else:
            resolved_config = CloudBerryConfig.from_mapping(config)

        if debug is not None:
            resolved_config.debug = debug
            if debug and resolved_config.env == "production":
                resolved_config.env = "development"
        if testing is not None:
            resolved_config.testing = testing
            if testing and resolved_config.env == "production":
                resolved_config.env = "testing"

        self.import_name = import_name
        self.config = resolved_config
        self.logger = logging.getLogger("cloudberry")

        self._module_registry = ModuleRegistry()
        self._module_resolver = ModuleResolver(self._module_registry)
        self._route_registry = RouteRegistry()
        self._root_container = DIContainer(name="root")
        self._middleware_manager = MiddlewareManager()
        self._lifecycle = LifecycleManager()
        self._exception_registry = ExceptionHandlerRegistry(
            debug=self.config.debug
        )
        self._adapter = FlaskAdapter(
            import_name=import_name,
            config=self.config,
            middleware_manager=self._middleware_manager,
            exception_registry=self._exception_registry,
            template_folder=template_folder,
            static_folder=static_folder,
        )
        self._standalone_controllers: dict[type[Any], Any] = {}
        self._bootstrapped = False

    @property
    def flask_app(self) -> Any:
        """Expose the underlying Flask app for WSGI deployment or advanced use."""
        return self._adapter.flask_app

    @property
    def routes(self) -> tuple[Any, ...]:
        """Return all routes currently registered on the application."""
        return self._route_registry.routes

    def register_module(self, module_cls: type[Module]) -> CloudBerry:
        """Register a single Module subclass."""
        self._module_registry.register(module_cls)
        return self

    def register_modules(self, modules: Iterable[type[Module]]) -> CloudBerry:
        """Register multiple Module subclasses."""
        self._module_registry.register_many(modules)
        return self

    def include_router(self, router: Router, prefix: str = "") -> CloudBerry:
        """Include a Router and its controller routes under an optional prefix."""
        self._route_registry.include_router(router, prefix=prefix)
        return self

    def add_middleware(
        self,
        middleware: Middleware | type[Middleware],
    ) -> CloudBerry:
        """Register a Middleware class or instance."""
        self._middleware_manager.add(middleware)
        return self

    def add_exception_handler(
        self,
        exc_type: type[Exception],
        handler: ExceptionHandler,
    ) -> CloudBerry:
        """Register a centralized handler for a specific exception type."""
        self._exception_registry.register(exc_type, handler)
        return self

    def on_startup(self, hook: LifecycleHook) -> CloudBerry:
        """Register an application startup lifecycle hook."""
        self._lifecycle.on_startup(hook)
        return self

    def on_shutdown(self, hook: LifecycleHook) -> CloudBerry:
        """Register an application shutdown lifecycle hook."""
        self._lifecycle.on_shutdown(hook)
        return self

    def bootstrap(self) -> CloudBerry:
        """Initialize modules, DI containers, routes, and startup hooks."""
        if self._bootstrapped:
            return self

        self._module_resolver.resolve_all()

        # Pre-resolve all controllers referenced by routes to catch missing
        # dependencies before serving any HTTP traffic.
        for route in self._route_registry.routes:
            self._resolve_controller(route.controller_cls)

        self._adapter.register_routes(
            self._route_registry.routes,
            self._resolve_controller,
        )
        self._lifecycle.startup()
        self._bootstrapped = True
        return self

    def shutdown(self) -> None:
        """Run shutdown hooks and destroy DI containers."""
        if not self._bootstrapped:
            return
        try:
            self._lifecycle.shutdown()
        finally:
            self._module_resolver.destroy_all()
            self._root_container.destroy()
            self._standalone_controllers.clear()
            self._bootstrapped = False

    def test_client(self) -> Any:
        """Bootstrap the application and return a Flask test client."""
        self.bootstrap()
        return self._adapter.flask_app.test_client()

    def run(
        self,
        host: str = "127.0.0.1",
        port: int = 8000,
        debug: bool | None = None,
        **kwargs: Any,
    ) -> None:
        """Bootstrap and start the development server (not for production use)."""
        self.bootstrap()
        self._adapter.run(host=host, port=port, debug=debug, **kwargs)

    def __call__(self, environ: Any, start_response: Any) -> Any:
        """WSGI entrypoint for production servers (e.g., Gunicorn, Waitress)."""
        self.bootstrap()
        return self._adapter.flask_app(environ, start_response)

    def _resolve_controller(self, controller_cls: type[Any]) -> Any:
        validate_controller_class(controller_cls)
        instance = self._module_resolver.get_controller_instance(controller_cls)
        if instance is not None:
            return instance

        if controller_cls not in self._standalone_controllers:
            self._standalone_controllers[controller_cls] = (
                self._root_container.instantiate(controller_cls)
            )
        return self._standalone_controllers[controller_cls]
