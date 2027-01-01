"""Framework-owned Response abstraction and result conversion rules."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from flask import Response as FlaskResponse
from werkzeug.wrappers import Response as WerkzeugResponse

from ..exceptions.base import ResponseError


@dataclass
class _CookieSpec:
    key: str
    value: str = ""
    max_age: int | None = None
    expires: Any = None
    path: str = "/"
    domain: str | None = None
    secure: bool = False
    httponly: bool = False
    samesite: str | None = None


@dataclass
class Response:
    """Represents an outgoing HTTP response."""

    body: bytes = b""
    status_code: int = 200
    headers: dict[str, str] = field(default_factory=dict)
    _cookies: list[_CookieSpec] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.status_code, int) or not (100 <= self.status_code <= 599):
            raise ResponseError(
                f"Invalid HTTP status code: {self.status_code!r}"
            )
        if isinstance(self.body, str):
            self.body = self.body.encode("utf-8")
        elif not isinstance(self.body, (bytes, bytearray)):
            raise ResponseError(
                f"Response body must be bytes or str, got {type(self.body).__name__}"
            )
        self.headers = dict(self.headers)

    @classmethod
    def text(
        cls,
        content: str,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create a plain text response."""
        merged = {"Content-Type": "text/plain; charset=utf-8"}
        if headers:
            merged.update(headers)
        return cls(
            body=content.encode("utf-8"),
            status_code=status_code,
            headers=merged,
        )

    @classmethod
    def html(
        cls,
        content: str,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create an HTML response."""
        merged = {"Content-Type": "text/html; charset=utf-8"}
        if headers:
            merged.update(headers)
        return cls(
            body=content.encode("utf-8"),
            status_code=status_code,
            headers=merged,
        )

    @classmethod
    def render(
        cls,
        template_name: str,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
        **context: Any,
    ) -> Response:
        """Render an HTML template from the configured ``template_folder``."""
        from ..integrations.flask import render_template_html

        rendered = render_template_html(template_name, **context)
        return cls.html(rendered, status_code=status_code, headers=headers)

    @classmethod
    def json(
        cls,
        data: Any,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create a JSON response."""
        try:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise ResponseError(
                f"Response data is not JSON-serializable: {exc}"
            ) from exc

        merged = {"Content-Type": "application/json; charset=utf-8"}
        if headers:
            merged.update(headers)
        return cls(body=body, status_code=status_code, headers=merged)

    @classmethod
    def empty(
        cls,
        status_code: int = 204,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create an empty response (default 204 No Content)."""
        return cls(
            body=b"",
            status_code=status_code,
            headers=dict(headers or {}),
        )

    @classmethod
    def redirect(
        cls,
        location: str,
        status_code: int = 302,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create an HTTP redirect response."""
        if not isinstance(location, str) or not location:
            raise ResponseError("Redirect location must be a non-empty string")
        merged = {"Location": location}
        if headers:
            merged.update(headers)
        return cls(body=b"", status_code=status_code, headers=merged)

    def set_cookie(
        self,
        key: str,
        value: str = "",
        max_age: int | None = None,
        expires: Any = None,
        path: str = "/",
        domain: str | None = None,
        secure: bool = False,
        httponly: bool = False,
        samesite: str | None = "Lax",
    ) -> Response:
        """Attach a cookie to the response."""
        self._cookies.append(
            _CookieSpec(
                key=key,
                value=value,
                max_age=max_age,
                expires=expires,
                path=path,
                domain=domain,
                secure=secure,
                httponly=httponly,
                samesite=samesite,
            )
        )
        return self

    def delete_cookie(
        self,
        key: str,
        path: str = "/",
        domain: str | None = None,
    ) -> Response:
        """Expire a cookie on the client."""
        return self.set_cookie(
            key=key,
            value="",
            max_age=0,
            expires=0,
            path=path,
            domain=domain,
        )

    def to_flask_response(self) -> FlaskResponse:
        """Convert this CloudBerry Response into a Flask Response."""
        flask_resp = FlaskResponse(
            response=self.body,
            status=self.status_code,
            headers=self.headers,
        )
        for cookie in self._cookies:
            flask_resp.set_cookie(
                key=cookie.key,
                value=cookie.value,
                max_age=cookie.max_age,
                expires=cookie.expires,
                path=cookie.path,
                domain=cookie.domain,
                secure=cookie.secure,
                httponly=cookie.httponly,
                samesite=cookie.samesite,
            )
        return flask_resp

    @classmethod
    def from_werkzeug(cls, werkzeug_response: WerkzeugResponse) -> Response:
        """Wrap an existing Werkzeug/Flask Response into a CloudBerry Response."""
        return cls(
            body=werkzeug_response.get_data(),
            status_code=werkzeug_response.status_code,
            headers=dict(werkzeug_response.headers),
        )

    @classmethod
    def from_result(cls, result: Any) -> Response:
        """Convert a controller return value into a CloudBerry Response.

        Supported return formats:
        - ``Response`` instance -> returned as-is
        - ``werkzeug.wrappers.Response`` / ``flask.Response`` -> wrapped
        - ``(body, status_code)`` or ``(body, status_code, headers)`` tuple
        - ``dict`` or ``list`` -> JSON response (200)
        - ``str`` -> plain text response (200)
        - ``bytes`` -> binary octet-stream response (200)
        - ``None`` -> empty 204 No Content response
        """
        if isinstance(result, cls):
            return result

        if isinstance(result, WerkzeugResponse):
            return cls.from_werkzeug(result)

        if isinstance(result, tuple):
            return cls._from_tuple(result)

        if isinstance(result, (dict, list)):
            return cls.json(result)

        if isinstance(result, str):
            return cls.text(result)

        if isinstance(result, bytes):
            return cls(
                body=result,
                headers={"Content-Type": "application/octet-stream"},
            )

        if result is None:
            return cls.empty(status_code=204)

        raise ResponseError(
            f"Unsupported controller return type: {type(result).__name__}. "
            "Expected Response, dict, list, str, bytes, None, or (body, status[, headers]) tuple."
        )

    @classmethod
    def _from_tuple(cls, result: tuple[Any, ...]) -> Response:
        if len(result) == 2:
            body, status_code = result
            headers = None
        elif len(result) == 3:
            body, status_code, headers = result
        else:
            raise ResponseError(
                f"Response tuple must have 2 or 3 elements, got {len(result)}"
            )

        if not isinstance(status_code, int) or isinstance(status_code, bool):
            raise ResponseError(
                f"Tuple status code must be an int, got {type(status_code).__name__}"
            )

        if headers is not None and not isinstance(headers, Mapping):
            raise ResponseError(
                f"Tuple headers must be a mapping, got {type(headers).__name__}"
            )

        if body is None:
            resp = cls.empty(status_code=status_code, headers=headers)
        elif isinstance(body, cls):
            resp = cls(
                body=body.body,
                status_code=status_code,
                headers={**body.headers, **dict(headers or {})},
                _cookies=list(body._cookies),
            )
        else:
            base = cls.from_result(body)
            merged_headers = dict(base.headers)
            if headers:
                merged_headers.update(headers)
            resp = cls(
                body=base.body,
                status_code=status_code,
                headers=merged_headers,
                _cookies=list(base._cookies),
            )

        return resp
