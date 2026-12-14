import logging
from cloudberry import CloudBerry, Response, Request
import json
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "data.json"

def read_data():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)
def write_data(data):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
)

app = CloudBerry()


@app.endpoint("GET", "/")
def home(request: Request):
    return Response.html("<h1>Welcome to CloudBerry Framework</h1>")


@app.endpoint("GET","/student-data")
def students_data(request: Request):
    data = read_data()

    if not data:
        return Response.json({
            "success":"False",
            "message": "Data not found",
        },404)
    
    return Response.json(data)

@app.endpoint("GET", "/student/{id}")
def student_data(request: Request):
    student_id = int(request.path_params["id"])
    data = read_data()

    found_student = next((item for item in data if item.get("id") == student_id),None)

    if found_student is None:
        return Response.json({
            "error": "Student not found"
        }, status_code=404)

    return Response.json({
        "student_id": student_id,
        "data": found_student
    })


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
