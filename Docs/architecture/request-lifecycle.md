# Request Lifecycle

When an HTTP request arrives at a CloudBerry application:

1. **WSGI Entry (`FlaskAdapter`)**: Flask receives the request and creates a CloudBerry `Request` object.
2. **Middleware `before_request`**: Registered middlewares run in registration order (`M1 -> M2 -> M3`).
   - If any middleware returns a non-`None` value (such as a `Response`), controller execution is skipped and that response proceeds to `after_request`.
3. **Route Dispatch**: Flask matches the URL rule and invokes the bound `Controller` method, passing `request` and any dynamic URL parameters.
4. **Response Conversion**: The controller's return value is converted by `Response.from_result()` into a `Response` object.
5. **Middleware `after_request`**: Registered middlewares run in reverse order (`M3 -> M2 -> M1`) and may inspect or modify the `Response`.
6. **Exception Handling**: If an exception is raised at any stage, `ExceptionHandlerRegistry` converts it into a predictable JSON error `Response`.
