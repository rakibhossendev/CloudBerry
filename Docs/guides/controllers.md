# Controllers

In CloudBerry v1.0.0, all HTTP endpoints are defined as methods on `Controller` subclasses using the `@endpoint` decorator.

## Defining a Controller

```python
from cloudberry import Controller, endpoint


class UserController(Controller):
    def __init__(self, user_service):
        self.user_service = user_service

    @endpoint("GET", "/")
    def get_users(self, request):
        return self.user_service.get_all()

    @endpoint("GET", "/<int:user_id>")
    def get_user(self, request, user_id):
        user = self.user_service.get_one(user_id)
        if user is None:
            return {"error": "User not found"}, 404
        return user
```

## Supported HTTP Methods

`@endpoint(method, path)` accepts:

- `GET`
- `POST`
- `PUT`
- `PATCH`
- `DELETE`
- `HEAD`
- `OPTIONS`

Method names are case-insensitive (`"get"` is normalized to `"GET"`).

## Common Mistakes

- **Not subclassing `Controller`:** Plain classes cannot be added to a `Router`.
- **Missing leading `/` in path:** `@endpoint("GET", "users")` raises `RoutingError`. Always start paths with `/`.
