"""Application configuration management for CloudBerry."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..exceptions.base import ConfigurationError

VALID_ENVS = {"development", "production", "testing"}


@dataclass
class CloudBerryConfig:
    """Validated configuration container for a CloudBerry application."""

    env: str = "production"
    debug: bool = False
    testing: bool = False
    secret_key: str | None = None
    max_content_length: int = 1_048_576
    json_sort_keys: bool = False
    extra: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.env, str) or self.env not in VALID_ENVS:
            raise ConfigurationError(
                f"Invalid env {self.env!r}; expected one of {sorted(VALID_ENVS)}"
            )
        if not isinstance(self.debug, bool):
            raise ConfigurationError(
                f"debug must be a bool, got {type(self.debug).__name__}"
            )
        if not isinstance(self.testing, bool):
            raise ConfigurationError(
                f"testing must be a bool, got {type(self.testing).__name__}"
            )
        if self.secret_key is not None and not isinstance(self.secret_key, str):
            raise ConfigurationError(
                f"secret_key must be a string or None, got {type(self.secret_key).__name__}"
            )
        if (
            not isinstance(self.max_content_length, int)
            or isinstance(self.max_content_length, bool)
            or self.max_content_length <= 0
        ):
            raise ConfigurationError(
                "max_content_length must be a positive integer"
            )
        if not isinstance(self.json_sort_keys, bool):
            raise ConfigurationError(
                f"json_sort_keys must be a bool, got {type(self.json_sort_keys).__name__}"
            )
        if not isinstance(self.extra, dict):
            raise ConfigurationError("extra configuration must be a dict")

    @classmethod
    def from_mapping(cls, mapping: dict[str, Any] | None) -> CloudBerryConfig:
        """Create a CloudBerryConfig from a dictionary."""
        if mapping is None:
            return cls()
        if not isinstance(mapping, dict):
            raise ConfigurationError(
                f"config must be a dict or CloudBerryConfig, got {type(mapping).__name__}"
            )

        known_fields = {
            "env",
            "debug",
            "testing",
            "secret_key",
            "max_content_length",
            "json_sort_keys",
        }
        kwargs: dict[str, Any] = {}
        extra: dict[str, Any] = {}
        for key, value in mapping.items():
            if key in known_fields:
                kwargs[key] = value
            else:
                extra[key] = value

        if extra:
            kwargs["extra"] = extra

        return cls(**kwargs)

    def to_flask_config(self) -> dict[str, Any]:
        """Translate CloudBerryConfig into Flask configuration keys."""
        flask_cfg: dict[str, Any] = {
            "DEBUG": self.debug,
            "TESTING": self.testing,
            "MAX_CONTENT_LENGTH": self.max_content_length,
        }
        if self.secret_key is not None:
            flask_cfg["SECRET_KEY"] = self.secret_key
        flask_cfg.update(self.extra)
        return flask_cfg
