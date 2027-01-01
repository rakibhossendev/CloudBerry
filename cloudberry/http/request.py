"""Framework-owned Request abstraction."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any
from urllib.parse import parse_qs, urlsplit

from ..exceptions.base import InvalidJSONError


class Request:
    """Represents an incoming HTTP request without exposing Flask internals."""

    def __init__(
        self,
        method: str = "GET",
        path: str = "/",
        url: str = "/",
        base_url: str = "",
        query_string: str = "",
        query_params: Mapping[str, Any] | None = None,
        path_params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        cookies: Mapping[str, str] | None = None,
        body: bytes = b"",
        form: Mapping[str, Any] | None = None,
        files: Mapping[str, Any] | None = None,
        json_loader: Any = None,
    ) -> None:
        self.method = method.upper()
        self.path = path or "/"
        self.url = url
        self.base_url = base_url
        self.query_string = query_string
        self.query_params: dict[str, Any] = dict(query_params or {})
        self.path_params: dict[str, Any] = dict(path_params or {})
        self.headers: Mapping[str, str] = headers if headers is not None else {}
        self.cookies: dict[str, str] = dict(cookies or {})
        self.body: bytes = body
        self.form: dict[str, Any] = dict(form or {})
        self.files: dict[str, Any] = dict(files or {})
        self._json_loader = json_loader
        self._cached_json: Any = _UNSET

    @classmethod
    def from_flask_request(
        cls,
        flask_request: Any,
        path_params: Mapping[str, Any] | None = None,
    ) -> Request:
        """Build a CloudBerry Request from a Flask request proxy."""
        raw_body = flask_request.get_data(cache=True)
        query_params = {
            key: values[0] if len(values) == 1 else values
            for key, values in flask_request.args.lists()
        }
        return cls(
            method=flask_request.method,
            path=flask_request.path,
            url=flask_request.url,
            base_url=flask_request.base_url,
            query_string=flask_request.query_string.decode("utf-8", errors="replace"),
            query_params=query_params,
            path_params=path_params or flask_request.view_args or {},
            headers=flask_request.headers,
            cookies=flask_request.cookies,
            body=raw_body,
            form=flask_request.form.to_dict(),
            files=flask_request.files.to_dict(),
        )

    @classmethod
    def from_raw(
        cls,
        method: str = "GET",
        target: str = "/",
        headers: Mapping[str, str] | None = None,
        body: bytes = b"",
    ) -> Request:
        """Construct a Request from raw HTTP parts (useful for unit tests)."""
        parsed = urlsplit(target)
        parsed_qs = parse_qs(parsed.query, keep_blank_values=True)
        flat_qs = {
            k: v[0] if len(v) == 1 else v for k, v in parsed_qs.items()
        }
        return cls(
            method=method,
            path=parsed.path or "/",
            url=target,
            query_string=parsed.query,
            query_params=flat_qs,
            headers=headers or {},
            body=body,
        )

    @property
    def data(self) -> bytes:
        """Alias for raw request body bytes."""
        return self.body

    @property
    def text(self) -> str:
        """Decode request body as UTF-8 text."""
        return self.body.decode("utf-8", errors="replace")

    @property
    def json(self) -> Any:
        """Parse and return JSON body, raising InvalidJSONError on failure."""
        if self._cached_json is not _UNSET:
            return self._cached_json

        if self._json_loader is not None:
            self._cached_json = self._json_loader()
            return self._cached_json

        if not self.body or not self.body.strip():
            raise InvalidJSONError("Request body is empty; expected valid JSON")

        try:
            self._cached_json = json.loads(self.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise InvalidJSONError("Malformed JSON in request body") from exc

        return self._cached_json

    def query(self, name: str, default: Any = None) -> Any:
        """Return a query parameter value or default if missing."""
        value = self.query_params.get(name, default)
        if isinstance(value, list):
            return value[0] if value else default
        return value

    def header(self, name: str, default: str | None = None) -> str | None:
        """Case-insensitive header lookup."""
        if hasattr(self.headers, "get"):
            val = self.headers.get(name)
            if val is not None:
                return val
        lower_name = name.lower()
        for key, value in self.headers.items():
            if key.lower() == lower_name:
                return value
        return default


_UNSET = object()
