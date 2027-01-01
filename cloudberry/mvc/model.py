"""Lightweight domain Model base class for CloudBerry MVC applications."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import is_dataclass
from typing import Any, TypeVar

T = TypeVar("T", bound="Model")


def _serialize_value(value: Any) -> Any:
    if isinstance(value, Model):
        return value.to_dict()
    if isinstance(value, list):
        return [_serialize_value(item) for item in value]
    if isinstance(value, tuple):
        return [_serialize_value(item) for item in value]
    if isinstance(value, dict):
        return {k: _serialize_value(v) for k, v in value.items()}
    return value


class Model:
    """Base class for domain models in CloudBerry MVC applications.

    Works with both plain classes and ``@dataclass`` models without introducing
    an ORM or external validation dependency.
    """

    def to_dict(self) -> dict[str, Any]:
        """Convert this model's public attributes into a JSON-ready dict."""
        if is_dataclass(self):
            return {
                key: _serialize_value(getattr(self, key))
                for key in self.__dataclass_fields__
                if not key.startswith("_")
            }
        return {
            key: _serialize_value(value)
            for key, value in vars(self).items()
            if not key.startswith("_")
        }

    @classmethod
    def from_dict(cls: type[T], data: Mapping[str, Any]) -> T:
        """Instantiate this model from a mapping of field names to values."""
        if not isinstance(data, Mapping):
            raise TypeError(
                f"{cls.__name__}.from_dict() expects a mapping, got {type(data).__name__}"
            )
        return cls(**dict(data))
