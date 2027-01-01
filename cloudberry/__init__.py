"""CloudBerry: A modular, object-oriented Python backend framework built on Flask."""

from .controllers import Controller, endpoint
from .core import CloudBerryConfig
from .core.application import CloudBerry
from .dependency import Scope, Service
from .exceptions import (
    BadRequestError,
    CircularDependencyError,
    CircularModuleError,
    CloudBerryError,
    ConfigurationError,
    ConflictError,
    DependencyError,
    DuplicateControllerError,
    DuplicateModuleError,
    DuplicateRouteError,
    DuplicateRouterError,
    ForbiddenError,
    HttpException,
    InternalServerError,
    InvalidJSONError,
    InvalidPrefixError,
    InvalidRouterError,
    MethodNotAllowedError,
    MissingDependencyError,
    ModuleError,
    NotFoundError,
    RequestError,
    ResponseError,
    RoutingError,
    UnauthorizedError,
    UnprocessableEntityError,
)
from .http import Request, Response, status
from .middleware import Middleware
from .modules import Module
from .mvc import Model, View
from .routing import Route, Router

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "CloudBerry",
    "CloudBerryConfig",
    "Module",
    "Controller",
    "Service",
    "Scope",
    "Router",
    "Route",
    "Request",
    "Response",
    "Middleware",
    "Model",
    "View",
    "endpoint",
    "status",
    "CloudBerryError",
    "ConfigurationError",
    "ModuleError",
    "DuplicateModuleError",
    "CircularModuleError",
    "DuplicateControllerError",
    "DependencyError",
    "MissingDependencyError",
    "CircularDependencyError",
    "RoutingError",
    "DuplicateRouteError",
    "InvalidPrefixError",
    "InvalidRouterError",
    "DuplicateRouterError",
    "HttpException",
    "BadRequestError",
    "UnauthorizedError",
    "ForbiddenError",
    "NotFoundError",
    "MethodNotAllowedError",
    "ConflictError",
    "UnprocessableEntityError",
    "InternalServerError",
    "RequestError",
    "InvalidJSONError",
    "ResponseError",
]
