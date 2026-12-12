import logging
from cloudberry import CloudBerry,Response,Request

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
)

app = CloudBerry()

@app.endpoint("GET","/")
def home(request: Request):
    return Response.html("<h1>Welcome to CloudBerry Framework</h1>")

if __name__ == "__main__":
    app.run(port=5000)