# CloudBerry Documentation

Welcome to the official documentation for **CloudBerry v1.0.0** — a modular, object-oriented Python backend framework built on top of Flask.

## Getting Started

- [Introduction](introduction.md) — What CloudBerry is and why it exists.
- [Installation](installation.md) — How to install CloudBerry and create a virtual environment.
- [Quick Start](quickstart.md) — Build and run your first CloudBerry API in minutes.

## Architecture

- [Architecture Overview](architecture/overview.md) — How CloudBerry layers on top of Flask.
- [Modular System](architecture/modular-system.md) — Module imports, exports, provider visibility, and step-by-step modular setup.
- [Request Lifecycle](architecture/request-lifecycle.md) — How an HTTP request flows through middleware, controllers, and error handlers.

## Developer Guides

- [Controllers](guides/controllers.md) — Class-based HTTP endpoints with `@endpoint`.
- [MVC Architecture](guides/mvc.md) — Using `Model`, `View`, and `Controller` with Jinja2 templates.
- [Services & Dependency Injection](guides/services.md) — Constructor injection and provider lifecycles.
- [Routing](guides/routing.md) — `Router`, prefixes, nested routers, and dynamic parameters.
- [Request and Response](guides/request-response.md) — Working with JSON, query params, headers, cookies, and status codes.
- [Middleware](guides/middleware.md) — `before_request`, `after_request`, ordering, and short-circuiting.
- [Error Handling](guides/error-handling.md) — Built-in HTTP exceptions and centralized error handling.
- [Configuration](guides/configuration.md) — Development vs. production settings.

## Examples & Deployment

- [Production Project Structure](examples/project-structure.md) — Production-ready folder layout and modular wiring.
- [Complete CRUD API](examples/crud-api.md) — A full in-memory Create, Read, Update, Delete API.
- [Production Deployment](deployment/production.md) — Running CloudBerry with Gunicorn or Waitress.

## API Reference & Development

- [API Reference](api-reference/overview.md) — Summary of public classes and methods.
- [Testing & Contributing](development/testing.md) — How to test CloudBerry apps and run the framework test suite.
- [Known Limitations](development/limitations.md) — What is intentionally excluded in v1.0.0.
