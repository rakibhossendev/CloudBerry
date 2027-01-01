# Architecture Overview

CloudBerry separates developer-facing abstractions from the underlying Flask web server.

## Layers

1. **Application Core (`CloudBerry`)**: Coordinates configuration, module registration, routing, middleware, lifecycle hooks, and error handling.
2. **Modular System (`Module`, `ModuleRegistry`, `ModuleResolver`)**: Validates module graphs, detects circular imports, and wires scoped dependency injection containers.
3. **Dependency Injection (`DIContainer`, `Service`)**: Resolves constructor dependencies and manages singleton, request, and transient lifetimes.
4. **Controllers & Routing (`Controller`, `@endpoint`, `Router`)**: Defines HTTP endpoints on classes and groups them under URL prefixes.
5. **HTTP Layer (`Request`, `Response`)**: Wraps incoming requests and converts controller return values into HTTP responses.
6. **Middleware (`Middleware`, `MiddlewareManager`)**: Runs `before_request` and `after_request` hooks around controller execution.
7. **Flask Adapter (`FlaskAdapter`)**: Translates CloudBerry routes, middleware, and error handlers into Flask/Werkzeug primitives.

## Why Isolate Flask?

Keeping Flask inside `cloudberry/integrations/flask.py` ensures that your controllers, services, and modules do not depend directly on Flask globals like `flask.request`.
