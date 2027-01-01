"""Middleware registration and ordered execution manager."""

from __future__ import annotations

from typing import Any

from ..exceptions.base import ResponseError
from ..http.request import Request
from ..http.response import Response
from .base import Middleware


class MiddlewareManager:
    """Manages ordered middleware execution around Flask's request lifecycle."""

    def __init__(self) -> None:
        self._middlewares: list[Middleware] = []

    @property
    def middlewares(self) -> tuple[Middleware, ...]:
        return tuple(self._middlewares)

    def add(self, middleware: Middleware | type[Middleware]) -> Middleware:
        """Register a Middleware subclass or instance."""
        if isinstance(middleware, type) and issubclass(middleware, Middleware):
            if middleware is Middleware:
                raise TypeError("Cannot register the base Middleware class directly")
            instance = middleware()
        elif isinstance(middleware, Middleware):
            instance = middleware
        else:
            raise TypeError(
                f"Expected a Middleware subclass or instance, got {middleware!r}"
            )

        on_init = getattr(instance, "on_init", None)
        if callable(on_init):
            on_init()

        self._middlewares.append(instance)
        return instance

    def run_before_request(self, request: Request) -> Response | None:
        """Execute ``before_request`` hooks in registration order."""
        for mw in self._middlewares:
            result = mw.before_request(request)
            if result is not None:
                return Response.from_result(result)
        return None

    def run_after_request(
        self,
        request: Request,
        response: Response,
    ) -> Response:
        """Execute ``after_request`` hooks in reverse registration order."""
        current = response
        for mw in reversed(self._middlewares):
            result = mw.after_request(request, current)
            if result is None:
                continue
            if not isinstance(result, Response):
                try:
                    current = Response.from_result(result)
                except ResponseError as exc:
                    raise ResponseError(
                        f"{type(mw).__name__}.after_request() returned invalid type "
                        f"{type(result).__name__}"
                    ) from exc
            else:
                current = result
        return current
