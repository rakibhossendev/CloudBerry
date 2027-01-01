"""View rendering helper for CloudBerry MVC applications."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..http.response import Response
from ..integrations.flask import render_template_html


class View:
    """Renders HTML templates into CloudBerry ``Response`` objects."""

    @staticmethod
    def render(
        template_name: str,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
        **context: Any,
    ) -> Response:
        """Render a Jinja2 template from the configured ``template_folder``."""
        html = render_template_html(template_name, **context)
        return Response.html(html, status_code=status_code, headers=headers)
