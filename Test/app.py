import sys
from pathlib import Path

# Allow running this file directly: python3 Test/app.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cloudberry import CloudBerry, Router
from Test.register import register_routes

app = CloudBerry()


# --- Direct inclusion: router defined right here in app.py ---
router = Router()


@router.endpoint("GET", "/status")
def status(request):
    return {"status": "ok"}


app.include_router(router, prefix="/health")


# --- Inclusion through a separate register.py file ---
register_routes(app)


if __name__ == "__main__":
    app.run(port=5000)
