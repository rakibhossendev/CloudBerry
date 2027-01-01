"""Base Middleware class for CloudBerry."""

from __future__ import annotations

from typing import Any

from ..http.request import Request
from ..http.response import Response


class Middleware:
    """Base class for HTTP request/response middleware.

    Subclasses may override ``before_request`` and/or ``after_request``.
    """

    def on_init(self) -> None:
        """Optional hook called when middleware is registered."""

    def before_request(self, request: Request) -> Any:
        """Run before the matched controller endpoint.

        Returning a non-``None`` value (such as a ``Response`` or ``dict``)
        short-circuits the request and skips the controller handler.
        """
        return None

    def after_request(self, request: Request, response: Response) -> Response:
        """Run after the controller endpoint (or short-circuiting middleware)."""
        return response
