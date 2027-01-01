"""Tests for CloudBerry MVC (Model, View, Controller) support."""

from dataclasses import dataclass

import pytest

from cloudberry import (
    CloudBerry,
    Controller,
    Model,
    Module,
    Response,
    Router,
    Service,
    View,
    endpoint,
)


@dataclass
class ProductModel(Model):
    id: int
    name: str
    price: float
    _internal_note: str = "hidden"


class PlainOrderModel(Model):
    def __init__(self, order_id: int, item: ProductModel):
        self.order_id = order_id
        self.item = item
        self._secret = "do-not-serialize"


def test_model_to_dict_and_from_dict():
    p = ProductModel.from_dict({"id": 1, "name": "Laptop", "price": 999.99})
    assert p.to_dict() == {"id": 1, "name": "Laptop", "price": 999.99}

    order = PlainOrderModel(order_id=10, item=p)
    assert order.to_dict() == {
        "order_id": 10,
        "item": {"id": 1, "name": "Laptop", "price": 999.99},
    }

    with pytest.raises(TypeError):
        ProductModel.from_dict("not-a-mapping")  # type: ignore[arg-type]


def test_mvc_view_and_response_render(tmp_path):
    templates_dir = tmp_path / "templates"
    templates_dir.mkdir()
    (templates_dir / "products.html").write_text(
        "<h1>{{ title }}</h1><ul>{% for p in products %}<li>{{ p.name }}</li>{% endfor %}</ul>",
        encoding="utf-8",
    )

    class ProductService(Service):
        def list_products(self):
            return [
                ProductModel(id=1, name="Keyboard", price=49.0),
                ProductModel(id=2, name="Mouse", price=25.0),
            ]

    class ProductController(Controller):
        def __init__(self, product_service: ProductService):
            self.product_service = product_service

        @endpoint("GET", "/html")
        def html_page(self, request):
            products = self.product_service.list_products()
            return View.render(
                "products.html",
                title="Catalog",
                products=[p.to_dict() for p in products],
            )

        @endpoint("GET", "/html-alt")
        def html_page_alt(self, request):
            return Response.render("products.html", title="Alt", products=[])

        @endpoint("GET", "/api")
        def json_api(self, request):
            return [p.to_dict() for p in self.product_service.list_products()]

        @endpoint("GET", "/missing-template")
        def missing_template(self, request):
            return View.render("does_not_exist.html")

    class ProductModule(Module):
        controllers = [ProductController]
        providers = [ProductService]

    app = CloudBerry(__name__, template_folder=str(templates_dir))
    router = Router(prefix="/products")
    router.add_controller(ProductController)
    app.register_modules([ProductModule])
    app.include_router(router)

    client = app.test_client()

    html_resp = client.get("/products/html")
    assert html_resp.status_code == 200
    assert "text/html" in html_resp.content_type
    body = html_resp.get_data(as_text=True)
    assert "<h1>Catalog</h1>" in body
    assert "<li>Keyboard</li>" in body
    assert "<li>Mouse</li>" in body

    alt_resp = client.get("/products/html-alt")
    assert alt_resp.status_code == 200
    assert "<h1>Alt</h1>" in alt_resp.get_data(as_text=True)

    json_resp = client.get("/products/api")
    assert json_resp.status_code == 200
    assert len(json_resp.get_json()) == 2

    missing_resp = client.get("/products/missing-template")
    assert missing_resp.status_code == 500
    assert missing_resp.get_json()["error"] == "Internal server error"
