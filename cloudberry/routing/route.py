"""Route definition and path normalization utilities."""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..controllers.base import Controller
from ..exceptions.base import InvalidPrefixError

_BRACE_PARAM_RE = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")


def normalize_prefix(prefix: str) -> str:
    """Validate and normalize a router prefix.

    - ``""`` and ``"/"`` normalize to ``""``
    - ``"/users/"`` normalizes to ``"/users"``
    - Rejects non-strings, missing leading ``/``, and ``?`` / ``#``
    """
    if not isinstance(prefix, str):
        raise InvalidPrefixError(
            f"prefix must be a string, got {type(prefix).__name__}"
        )
    if not prefix or prefix == "/":
        return ""
    if not prefix.startswith("/"):
        raise InvalidPrefixError(f"prefix must start with '/': {prefix!r}")
    if "?" in prefix or "#" in prefix:
        raise InvalidPrefixError(
            f"prefix must not contain '?' or '#': {prefix!r}"
        )
    return prefix.rstrip("/")


def join_paths(prefix: str, path: str) -> str:
    """Join a normalized prefix and a route path."""
    if not prefix:
        return path
    if path == "/":
        return prefix
    return f"{prefix}{path}"


def to_flask_path(path: str) -> str:
    """Convert ``{param}`` style segments to Werkzeug ``<param>`` rules.

    Existing Werkzeug rules like ``<int:user_id>`` are preserved as-is.
    """
    return _BRACE_PARAM_RE.sub(r"<\1>", path)


@dataclass(frozen=True)
class Route:
    """Represents a resolved route bound to a Controller method."""

    method: str
    path: str
    flask_path: str
    controller_cls: type[Controller]
    handler_name: str
