import logging
from cloudberry import CloudBerry, Response, Request

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
)
app = CloudBerry()


@app.endpoint("GET", "/")
def home(request: Request):
    return Response.html("<h1>Welcome to CloudBerry Framework</h1>")


@app.endpoint("GET", "/hello")
def hello(request: Request):
    name = request.query("name", "Developer")
    return {"message": f"Hello, {name}!"}


@app.endpoint("POST", "/users")
def create_user(request: Request):
    try:
        data = request.json()
        print(data)

    except (ValueError, UnicodeDecodeError):
        return Response.json({"error": "Invalid JSON"}, 400)
    if not isinstance(data, dict) or not data.get("name"):
        return Response.json({"error": "Name is required"}, 422)

    return Response.json({"message": "User created", "user": data}, 201)


@app.endpoint("PATCH", "/users/1")
def edit_user(request: Request):
    try:
        data = request.json()
    except (ValueError, UnicodeDecodeError):
        return Response.json({"message: Invalid json"})

    return Response.json(
        {
            "message": "User edited successfully",
            "data": data,
        }
    )


if __name__ == "__main__":
    app.run(port=5000)
