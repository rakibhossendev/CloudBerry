from Test.router.students import router as student_router


# Include routers from a separate registration file
def register_routes(app):
    app.include_router(student_router, prefix="/api/v1")
