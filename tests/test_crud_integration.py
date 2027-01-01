"""End-to-end CRUD integration test matching CloudBerry v1.0.0 developer experience."""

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

    def get_one(self, user_id):
        return next((u for u in self.users if u["id"] == user_id), None)

    def create(self, data):
        if not isinstance(data, dict):
            raise BadRequestError("JSON object expected")
        if not data.get("name") or not data.get("email"):
            raise UnprocessableEntityError("Both 'name' and 'email' are required")

        user = {
            "id": self.next_id,
            "name": data["name"],
            "email": data["email"],
        }
        self.users.append(user)
        self.next_id += 1
        return user

    def update(self, user_id, data):
        if not isinstance(data, dict):
            raise BadRequestError("JSON object expected")
        user = self.get_one(user_id)
        if user is None:
            raise NotFoundError("User not found")
        if "name" in data:
            user["name"] = data["name"]
        if "email" in data:
            user["email"] = data["email"]
        return user

    def delete(self, user_id):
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


def create_crud_app():
    app = CloudBerry(__name__)
    router = Router(prefix="/users")
    router.add_controller(UserController)
    app.register_modules([UserModule])
    app.include_router(router)
    return app


def test_full_crud_lifecycle():
    app = create_crud_app()
    client = app.test_client()

    # Read empty
    assert client.get("/users").get_json() == []

    # Invalid create (missing fields)
    assert client.post("/users", json={"name": "OnlyName"}).status_code == 422

    # Invalid JSON
    assert (
        client.post(
            "/users",
            data=b"{bad",
            content_type="application/json",
        ).status_code
        == 400
    )

    # Create
    created = client.post(
        "/users",
        json={"name": "Rakib", "email": "rakib@example.com"},
    )
    assert created.status_code == 201
    assert created.get_json() == {
        "id": 1,
        "name": "Rakib",
        "email": "rakib@example.com",
    }

    # Read all & Read one
    assert len(client.get("/users").get_json()) == 1
    assert client.get("/users/1").get_json()["name"] == "Rakib"
    assert client.get("/users/999").status_code == 404

    # Update
    updated = client.put("/users/1", json={"name": "Rakib Hossen"})
    assert updated.status_code == 200
    assert updated.get_json()["name"] == "Rakib Hossen"
    assert client.put("/users/999", json={"name": "Ghost"}).status_code == 404

    # Delete
    assert client.delete("/users/1").status_code == 204
    assert client.get("/users/1").status_code == 404
    assert client.delete("/users/1").status_code == 404
