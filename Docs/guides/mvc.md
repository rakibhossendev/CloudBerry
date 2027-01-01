# MVC Architecture (Model-View-Controller)

CloudBerry supports the **MVC (Model-View-Controller)** pattern out of the box. You can use it to render HTML pages with Jinja2 templates, build JSON APIs, or combine both in the same application.

## The Three Layers

1. **Model (`Model`)**: Represents your domain data and structures (`to_dict()`, `from_dict()`).
2. **View (`View` / `Response.render()`)**: Renders HTML templates from `template_folder` using Flask's built-in Jinja2 engine (or returns JSON for API endpoints).
3. **Controller (`Controller`)**: Receives HTTP requests, calls a `Service`, and returns a `View` or JSON data.

---

## 1. Model

Subclass `Model` (works with both `@dataclass` and plain Python classes):

```python
from dataclasses import dataclass
from cloudberry import Model


@dataclass
class User(Model):
    id: int
    name: str
    email: str
```

`Model` provides:
- `user.to_dict()` — serializes public attributes (skipping `_private` fields) and nested `Model` objects.
- `User.from_dict(data)` — instantiates the model from a dictionary.

---

## 2. View

Place HTML templates inside your configured `template_folder` (defaults to `"templates"`):

```html
<!-- templates/users/list.html -->
<!doctype html>
<html>
  <body>
    <h1>{{ title }}</h1>
    <ul>
      {% for user in users %}
        <li>{{ user.name }} ({{ user.email }})</li>
      {% endfor %}
    </ul>
  </body>
</html>
```

Render a template using `View.render()` or `Response.render()`:

```python
from cloudberry import View

return View.render("users/list.html", title="All Users", users=users)
```

If a template is missing, CloudBerry logs the error and returns a safe `500` response without leaking file paths in production (`debug=False`).

---

## 3. Controller + Service + Module

```python
from cloudberry import CloudBerry, Controller, Module, Router, Service, View, endpoint


class UserService(Service):
    def __init__(self):
        self._users = [
            User(id=1, name="Rakib", email="rakib@example.com"),
            User(id=2, name="Arpa", email="arpa@example.com"),
        ]

    def get_all(self) -> list[User]:
        return list(self._users)


class UserController(Controller):
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    # HTML View endpoint
    @endpoint("GET", "/")
    def list_page(self, request):
        users = [u.to_dict() for u in self.user_service.get_all()]
        return View.render("users/list.html", title="Users", users=users)

    # JSON API endpoint
    @endpoint("GET", "/api")
    def list_json(self, request):
        return [u.to_dict() for u in self.user_service.get_all()]


class UserModule(Module):
    controllers = [UserController]
    providers = [UserService]


app = CloudBerry(__name__, template_folder="templates", static_folder="static")
router = Router(prefix="/users")
router.add_controller(UserController)

app.register_modules([UserModule])
app.include_router(router)
```

## Notes

- `Model` is a lightweight domain helper, **not** a database ORM or schema-validation engine.
- Static assets in `static_folder` (default `"static"`) are served automatically by Flask at `/static/...`.
