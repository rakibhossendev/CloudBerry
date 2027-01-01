# Routing

`Router` groups controller endpoints under a URL prefix and supports nested routers.

## Basic Usage

```python
from cloudberry import Router

users_router = Router(prefix="/users")
users_router.add_controller(UserController)

app.include_router(users_router)
```

## Nested Routers

```python
api_router = Router(prefix="/api/v1")
api_router.include_router(users_router)

app.include_router(api_router)
# Endpoints are now served under /api/v1/users
```

## Dynamic URL Parameters

Both Werkzeug-style (`/<int:user_id>`) and brace-style (`/{user_id}`) parameters are supported:

```python
@endpoint("GET", "/<int:user_id>")
def get_user(self, request, user_id):
    return {"id": user_id}
```

## Validation Rules

- Duplicate `(method, path)` registrations raise `DuplicateRouteError`.
- Failed `app.include_router()` calls are atomic and register nothing.
- Including the same `Router` instance twice raises `DuplicateRouterError`.
- Prefixes must start with `/` (or be `""`) and cannot contain `?` or `#`.
