# Error Handling

CloudBerry provides a centralized exception system so errors produce predictable JSON responses.

## Built-in HTTP Exceptions

Raise any `HttpException` subclass inside a controller or service:

- `BadRequestError` (400)
- `UnauthorizedError` (401)
- `ForbiddenError` (403)
- `NotFoundError` (404)
- `MethodNotAllowedError` (405)
- `ConflictError` (409)
- `UnprocessableEntityError` (422)
- `InternalServerError` (500)
- `InvalidJSONError` (400)

Example:

```python
from cloudberry import NotFoundError

user = self.user_service.get_one(user_id)
if user is None:
    raise NotFoundError("User not found")
```

## Custom Exception Handlers

```python
class DomainError(Exception):
    pass


app.add_exception_handler(
    DomainError,
    lambda exc: ({"error": str(exc)}, 422),
)
```

## Production vs. Development Safety

- **Production (`debug=False`):** Unhandled exceptions return `{"error": "Internal server error", "status_code": 500}`. Stack traces and internal messages are never exposed to clients.
- **Development (`debug=True`):** Responses include `exception_type` and `detail` to help debugging.
