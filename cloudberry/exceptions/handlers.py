"""Centralized exception handling and HTTP error formatting."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from werkzeug.exceptions import HTTPException as WerkzeugHTTPException

from ..http.response import Response
from .base import HttpException

logger = logging.getLogger("cloudberry.exceptions")

ExceptionHandler = Callable[[Exception], Any]


class ExceptionHandlerRegistry:
    """Manages custom and default exception handlers for CloudBerry."""

    def __init__(self, debug: bool = False) -> None:
        self.debug = debug
        self._handlers: dict[type[Exception], ExceptionHandler] = {}

    def register(
        self,
        exc_type: type[Exception],
        handler: ExceptionHandler,
    ) -> None:
        """Register a custom handler for a specific exception class."""
        if not (isinstance(exc_type, type) and issubclass(exc_type, Exception)):
            raise TypeError(
                f"Expected an Exception subclass, got {exc_type!r}"
            )
        if not callable(handler):
            raise TypeError(
                f"Exception handler must be callable, got {type(handler).__name__}"
            )
        self._handlers[exc_type] = handler

    def resolve_handler(self, exc: Exception) -> ExceptionHandler | None:
        """Find the most specific registered handler for an exception instance."""
        for cls in type(exc).__mro__:
            if cls in self._handlers:
                return self._handlers[cls]
        return None

    def handle(self, exc: Exception) -> Response:
        """Convert any exception into a safe, predictable CloudBerry Response."""
        custom = self.resolve_handler(exc)
        if custom is not None:
            result = custom(exc)
            return Response.from_result(result)

        if isinstance(exc, HttpException):
            payload: dict[str, Any] = {
                "error": exc.message,
                "status_code": exc.status_code,
            }
            if exc.details is not None:
                payload["details"] = exc.details
            return Response.json(payload, status_code=exc.status_code)

        if isinstance(exc, WerkzeugHTTPException):
            status_code = exc.code or 500
            message = exc.description if status_code < 500 else "Internal server error"
            if status_code == 404:
                message = "Route not found"
            elif status_code == 405:
                message = "Method not allowed"

            payload = {
                "error": message,
                "status_code": status_code,
            }
            headers = None
            if status_code == 405 and getattr(exc, "valid_methods", None):
                headers = {"Allow": ", ".join(sorted(exc.valid_methods))}
            return Response.json(payload, status_code=status_code, headers=headers)

        logger.exception("Unhandled exception during request processing")

        payload = {
            "error": "Internal server error",
            "status_code": 500,
        }
        if self.debug:
            payload["detail"] = str(exc)
            payload["exception_type"] = type(exc).__name__

        return Response.json(payload, status_code=500)
