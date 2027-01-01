# Complete CRUD API Example

This example demonstrates a full Create, Read, Update, Delete API using an in-memory store.

> **Note:** The in-memory list below is for demonstration only and is not persistent production storage.

```python
from cloudberry import (
    BadRequestError,
    CloudBerry,
    Controller,
    Module,
    NotFoundError,
    Router,
    Service,
    UnprocessableEntityError,
    endpoint,
)


class UserService(Service):
    def __init__(self):
        self.users = []
        self.next_id = 1

    def get_all(self):
        return list(self.users)

    def get_one(self, user_id: int):
        return next((u for u in self.users if u["id"] == user_id), None)

    def create(self, data):
        if not isinstance(data, dict):
            raise BadRequestError("JSON object expected")
        if not data.get("name") or not data.get("email"):
            raise UnprocessableEntityError("Both 'name' and 'email' are required")

        user = {"id": self.next_id, "name": data["name"], "email": data["email"]}
        self.users.append(user)
        self.next_id += 1
        return user

    def update(self, user_id: int, data):
        user = self.get_one(user_id)
        if user is None:
            raise NotFoundError("User not found")
        if "name" in data:
            user["name"] = data["name"]
        if "email" in data:
            user["email"] = data["email"]
        return user

    def delete(self, user_id: int):
        user = self.get_one(user_id)
        if user is None:
            raise NotFoundError("User not found")
        self.users.remove(user)


class UserController(Controller):
    def __init__(self, user_service: UserService):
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

    @endpoint("POST", "/")
    def create_user(self, request):
        return self.user_service.create(request.json), 201

    @endpoint("PUT", "/<int:user_id>")
    def update_user(self, request, user_id):
        return self.user_service.update(user_id, request.json)

    @endpoint("DELETE", "/<int:user_id>")
    def delete_user(self, request, user_id):
        self.user_service.delete(user_id)
        return None


class UserModule(Module):
    controllers = [UserController]
    providers = [UserService]


app = CloudBerry(__name__)
router = Router(prefix="/users")
router.add_controller(UserController)

app.register_modules([UserModule])
app.include_router(router)

if __name__ == "__main__":
    app.run(port=5000)
```
