# Request and Response

CloudBerry provides its own `Request` and `Response` classes so you never have to import Flask's request object directly.

## Reading the Request

Inside any controller method, the first parameter after `self` is `request`:

- `request.json` — Parsed JSON body (raises `InvalidJSONError` -> HTTP 400 if empty or malformed).
- `request.query("name", default)` — Query parameter lookup.
- `request.query_params` — Dictionary of all query parameters.
- `request.path_params` — Dictionary of dynamic route parameters.
- `request.header("Authorization")` — Case-insensitive header lookup.
- `request.headers` — Request headers mapping.
- `request.cookies` — Dictionary of cookies.
- `request.method`, `request.path`, `request.url`, `request.query_string`.
- `request.form`, `request.files`, `request.body`, `request.text`.

## Returning Responses

Controllers can return convenient Python values or explicit `Response` objects:

| Return Value | Resulting HTTP Response |
|---|---|
| `{"ok": True}` or `[1, 2]` | `200 OK`, JSON body |
| `"Hello"` | `200 OK`, `text/plain` body |
| `b"bytes"` | `200 OK`, `application/octet-stream` |
| `None` | `204 No Content`, empty body |
| `(body, 201)` | Custom status code |
| `(body, 201, {"X-Id": "1"})` | Custom status code and headers |
| `Response.html("<h1>Hi</h1>")` | `200 OK`, `text/html` body |
| `Response.redirect("/login")` | `302 Found` redirect |

Returning an unsupported object (such as `object()` or an unconvertible `int`) raises `ResponseError` (HTTP 500).
