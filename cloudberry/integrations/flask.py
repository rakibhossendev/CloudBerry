"""Isolated Flask and Werkzeug integration adapter for CloudBerry."""

from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import Any

from flask import Flask, g, render_template
from flask import request as flask_request
from jinja2 import TemplateNotFound
from werkzeug.exceptions import HTTPException as WerkzeugHTTPException

from ..core.config import CloudBerryConfig
from ..exceptions.base import CloudBerryError
from ..exceptions.handlers import ExceptionHandlerRegistry
from ..http.request import Request
from ..http.response import Response
from ..middleware.manager import MiddlewareManager
from ..routing.route import Route


def render_template_html(template_name: str, **context: Any) -> str:
    """Render a Jinja2 template via Flask's template engine."""
    if not isinstance(template_name, str) or not template_name:
        raise ValueError("template_name must be a non-empty string")
    try:
        return render_template(template_name, **context)
    except TemplateNotFound as exc:
        raise CloudBerryError(
            f"Template not found: {template_name}"
        ) from exc


class FlaskAdapter:
    """Bridges CloudBerry abstractions to an underlying Flask application."""

    def __init__(
        self,
        import_name: str,
        config: CloudBerryConfig,
        middleware_manager: MiddlewareManager,
        exception_registry: ExceptionHandlerRegistry,
        template_folder: str | None = "templates",
        static_folder: str | None = "static",
    ) -> None:
        self.flask_app = Flask(
            import_name,
            template_folder=template_folder,
            static_folder=static_folder,
        )
        self.flask_app.config.update(config.to_flask_config())
        self.config = config
        self.middleware_manager = middleware_manager
        self.exception_registry = exception_registry
        self._registered_endpoints: set[str] = set()
        self._hooks_installed = False

        self._install_lifecycle_hooks()
        self._install_error_handlers()

    def _install_lifecycle_hooks(self) -> None:
        if self._hooks_installed:
            return

        @self.flask_app.before_request
        def _cloudberry_before_request() -> Any:
            cb_request = Request.from_flask_request(flask_request)
            g._cloudberry_request = cb_request
            g._cloudberry_request_cache = {}
            g._cloudberry_response = None

            short_circuit = self.middleware_manager.run_before_request(cb_request)
            if short_circuit is not None:
                g._cloudberry_response = short_circuit
                return short_circuit.to_flask_response()
            return None

        @self.flask_app.after_request
        def _cloudberry_after_request(flask_response: Any) -> Any:
            if not self.middleware_manager.middlewares:
                return flask_response

            cb_request = getattr(g, "_cloudberry_request", None)
            if cb_request is None:
                cb_request = Request.from_flask_request(flask_request)

            cb_response = getattr(g, "_cloudberry_response", None)
            if cb_response is None:
                cb_response = Response.from_werkzeug(flask_response)

            processed = self.middleware_manager.run_after_request(
                cb_request,
                cb_response,
            )
            return processed.to_flask_response()

        self._hooks_installed = True

    def _install_error_handlers(self) -> None:
        def _handle_exception(exc: Exception) -> Any:
            cb_response = self.exception_registry.handle(exc)
            g._cloudberry_response = cb_response
            return cb_response.to_flask_response()

        self.flask_app.register_error_handler(Exception, _handle_exception)
        self.flask_app.register_error_handler(WerkzeugHTTPException, _handle_exception)

    def register_routes(
        self,
        routes: tuple[Route, ...],
        controller_resolver: Callable[[type[Any]], Any],
    ) -> None:
        """Bind CloudBerry routes to Flask URL rules without closure bugs."""
        for index, route in enumerate(routes):
            endpoint_name = (
                f"cb_{index}_{route.method}_"
                f"{route.controller_cls.__name__}_{route.handler_name}"
            )
            if endpoint_name in self._registered_endpoints:
                continue

            view_func = self._make_view_func(route, controller_resolver)
            self.flask_app.add_url_rule(
                rule=route.flask_path,
                endpoint=endpoint_name,
                view_func=view_func,
                methods=[route.method],
            )
            self._registered_endpoints.add(endpoint_name)

    @staticmethod
    def _make_view_func(
        route: Route,
        controller_resolver: Callable[[type[Any]], Any],
    ) -> Callable[..., Any]:
        method_obj = getattr(route.controller_cls, route.handler_name)
        sig = inspect.signature(method_obj)
        params = [
            p
            for name, p in sig.parameters.items()
            if name != "self"
        ]
        accepts_var_kw = any(
            p.kind == inspect.Parameter.VAR_KEYWORD for p in params
        )
        accepted_names = {
            p.name
            for p in params
            if p.kind
            in (
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                inspect.Parameter.KEYWORD_ONLY,
            )
        }

        def view_func(**url_kwargs: Any) -> Any:
            controller = controller_resolver(route.controller_cls)
            handler = getattr(controller, route.handler_name)

            cb_request: Request | None = getattr(g, "_cloudberry_request", None)
            if cb_request is None:
                cb_request = Request.from_flask_request(
                    flask_request,
                    path_params=url_kwargs,
                )
            else:
                cb_request.path_params = dict(url_kwargs)

            if accepts_var_kw:
                result = handler(cb_request, **url_kwargs)
            else:
                filtered_kwargs = {
                    k: v for k, v in url_kwargs.items() if k in accepted_names
                }
                result = handler(cb_request, **filtered_kwargs)

            cb_response = Response.from_result(result)
            g._cloudberry_response = cb_response
            return cb_response.to_flask_response()

        view_func.__name__ = f"{route.controller_cls.__name__}_{route.handler_name}"
        return view_func

    def run(
        self,
        host: str = "127.0.0.1",
        port: int = 8000,
        debug: bool | None = None,
        **kwargs: Any,
    ) -> None:
        """Run Flask's built-in development server."""
        effective_debug = self.config.debug if debug is None else debug
        self.flask_app.run(
            host=host,
            port=port,
            debug=effective_debug,
            **kwargs,
        )
