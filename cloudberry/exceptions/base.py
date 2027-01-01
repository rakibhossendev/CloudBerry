"""Base and domain-specific exceptions for CloudBerry."""

from __future__ import annotations

from typing import Any


class CloudBerryError(Exception):
    """Base exception for all CloudBerry framework errors."""


class ConfigurationError(CloudBerryError, ValueError):
    """Raised when application configuration is invalid."""


# --- Module exceptions ---


class ModuleError(CloudBerryError):
    """Base exception for module registration and resolution errors."""


class DuplicateModuleError(ModuleError):
    """Raised when the same module class is registered more than once."""


class CircularModuleError(ModuleError):
    """Raised when a circular module import dependency is detected."""


class DuplicateControllerError(ModuleError):
    """Raised when the same controller is claimed by multiple modules."""


# --- Dependency Injection exceptions ---


class DependencyError(CloudBerryError):
    """Base exception for dependency injection errors."""


class MissingDependencyError(DependencyError):
    """Raised when a required dependency cannot be resolved in scope."""


class CircularDependencyError(DependencyError):
    """Raised when a circular dependency exists between providers."""


# --- Routing exceptions ---
# Subclass ValueError/TypeError so standard except-clauses keep working.


class RoutingError(CloudBerryError, ValueError):
    """Base class for CloudBerry routing errors."""


class DuplicateRouteError(RoutingError):
    """Raised when a route is already registered."""


class InvalidPrefixError(RoutingError):
    """Raised when a router prefix is invalid."""


class InvalidRouterError(CloudBerryError, TypeError):
    """Raised when a non-Router object is passed where a Router is required."""


class DuplicateRouterError(RoutingError):
    """Raised when the same Router is included more than once."""


# --- HTTP / Request / Response exceptions ---


class HttpException(CloudBerryError):
    """HTTP-aware exception that maps cleanly to an HTTP status code."""

    def __init__(
        self,
        message: str = "HTTP error",
        status_code: int = 500,
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


class BadRequestError(HttpException):
    """400 Bad Request."""

    def __init__(self, message: str = "Bad request", details: Any = None) -> None:
        super().__init__(message=message, status_code=400, details=details)


class UnauthorizedError(HttpException):
    """401 Unauthorized."""

    def __init__(self, message: str = "Unauthorized", details: Any = None) -> None:
        super().__init__(message=message, status_code=401, details=details)


class ForbiddenError(HttpException):
    """403 Forbidden."""

    def __init__(self, message: str = "Forbidden", details: Any = None) -> None:
        super().__init__(message=message, status_code=403, details=details)


class NotFoundError(HttpException):
    """404 Not Found."""

    def __init__(self, message: str = "Not found", details: Any = None) -> None:
        super().__init__(message=message, status_code=404, details=details)


class MethodNotAllowedError(HttpException):
    """405 Method Not Allowed."""

    def __init__(
        self,
        message: str = "Method not allowed",
        details: Any = None,
    ) -> None:
        super().__init__(message=message, status_code=405, details=details)


class ConflictError(HttpException):
    """409 Conflict."""

    def __init__(self, message: str = "Conflict", details: Any = None) -> None:
        super().__init__(message=message, status_code=409, details=details)


class UnprocessableEntityError(HttpException):
    """422 Unprocessable Entity."""

    def __init__(
        self,
        message: str = "Unprocessable entity",
        details: Any = None,
    ) -> None:
        super().__init__(message=message, status_code=422, details=details)


class InternalServerError(HttpException):
    """500 Internal Server Error."""

    def __init__(
        self,
        message: str = "Internal server error",
        details: Any = None,
    ) -> None:
        super().__init__(message=message, status_code=500, details=details)


class RequestError(BadRequestError):
    """Raised when an incoming HTTP request is malformed."""


class InvalidJSONError(RequestError):
    """Raised when the request body is not valid JSON."""

    def __init__(
        self,
        message: str = "Invalid JSON payload",
        details: Any = None,
    ) -> None:
        super().__init__(message=message, details=details)


class ResponseError(CloudBerryError, TypeError):
    """Raised when an endpoint returns an unsupported or invalid response."""
