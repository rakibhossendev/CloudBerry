# Middleware

Middleware runs before and after controller endpoints using Flask's request lifecycle hooks.

## Creating Middleware

```python
from cloudberry import Middleware, Response


class AuthMiddleware(Middleware):
    def before_request(self, request):
        if request.path.startswith("/admin") and not request.header("Authorization"):
            return Response.json({"error": "Unauthorized"}, status_code=401)
        return None

    def after_request(self, request, response):
        response.headers["X-Powered-By"] = "CloudBerry"
        return response
```

Register middleware on the application:

```python
app.add_middleware(AuthMiddleware)
```

## Execution Order

- `before_request` runs in **registration order** (`M1 -> M2 -> M3`).
- `after_request` runs in **reverse registration order** (`M3 -> M2 -> M1`).
- Returning a non-`None` value from `before_request` short-circuits the request and skips the controller.
