# API Reference

All public symbols are exported from the top-level `cloudberry` package:

```python
from cloudberry import (
    CloudBerry,
    CloudBerryConfig,
    Module,
    Controller,
    Service,
    Scope,
    Router,
    Route,
    Request,
    Response,
    Middleware,
    Model,
    View,
    endpoint,
    status,
)
```

## `CloudBerry(import_name="cloudberry", config=None, debug=None, testing=None, template_folder="templates", static_folder="static")`

- `register_module(module_cls)` / `register_modules(modules)`
- `include_router(router, prefix="")`
- `add_middleware(middleware)`
- `add_exception_handler(exc_type, handler)`
- `on_startup(hook)` / `on_shutdown(hook)`
- `bootstrap()` / `shutdown()`
- `test_client()`
- `run(host="127.0.0.1", port=8000, debug=None, **kwargs)`

## `Model` & `View` (MVC)

- `Model.to_dict()` / `Model.from_dict(data)`
- `View.render(template_name, status_code=200, headers=None, **context)` (also `Response.render(...)`)

## `Module`

Class attributes: `imports`, `controllers`, `providers`, `exports`.  
Lifecycle hooks: `on_init()`, `on_destroy()`.

## `Controller` & `@endpoint(method, path="/")`

Subclass `Controller` and decorate methods with `@endpoint("GET", "/path")`.

## `Router(prefix="")`

- `add_controller(controller_cls, prefix="")`
- `include_router(router, prefix="")`
- `has_route(method, path)`
- `routes` (property)
