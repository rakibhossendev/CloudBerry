from cloudberry import Router,Request

router = Router()

@router.endpoint("GET","/students")
def students_data(request: Request):
    return {
        "students": [
            {"id": 1, "name": "Rakib"},
            {"id": 2, "name": "Arpa"}
        ]
    }