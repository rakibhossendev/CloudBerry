# Services & Dependency Injection

Services hold business logic and data access. They inherit from `Service` and are injected into controllers (or other services) through `__init__`.

## Defining a Service

```python
from cloudberry import Service


class UserService(Service):
    def __init__(self):
        self.users = []

    def get_all(self):
        return self.users
```

## Constructor Injection

CloudBerry resolves constructor parameters in two ways:

1. **Type annotation (recommended):** `def __init__(self, user_service: UserService):`
2. **Parameter name fallback:** If no type annotation is present, CloudBerry matches the `snake_case` name (`user_service` -> `UserService`) against providers visible in that module.

## Provider Scopes

- `Scope.SINGLETON` (default): One shared instance per module, reused across requests.
- `Scope.REQUEST`: One instance per HTTP request when resolved with a request cache.
- `Scope.TRANSIENT`: A new instance every time it is resolved.

## Lifecycle Hooks

Services and modules may define optional `on_init(self)` and `on_destroy(self)` methods. `on_destroy()` is called when `app.shutdown()` runs.
