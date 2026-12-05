import pytest

from inventory.models import Product
from inventory.service import InventoryService
from inventory.exceptions import (
    ProductNotFoundError,
    DuplicateProductError,
    InvalidProductError,
    InvalidQuantityError,
    InsufficientStockError
)


@pytest.fixture
def service():
    products = [
        Product("P001", "Laptop", 15, 850.0),
        Product("P002", "Keyboard", 30, 45.0),
        Product("P003", "Mouse", 50, 25.0)
    ]

    return InventoryService(products)


def test_list_products(service):
    assert len(service.list_products()) == 3


def test_add_product(service):
    product = service.add_product(
        "P004", "Monitor", 20, 180.0
    )

    assert product.id == "P004"
    assert product.name == "Monitor"
    assert product.stock == 20
    assert product.price == 180.0
    assert len(service.list_products()) == 4


def test_duplicate_product(service):
    with pytest.raises(DuplicateProductError):
        service.add_product(
            "p001", "Laptop", 10, 850.0
        )


def test_find_product(service):
    product = service.find_product("P001")

    assert product.name == "Laptop"


def test_find_product_lowercase(service):
    product = service.find_product("p002")

    assert product.name == "Keyboard"


def test_product_not_found(service):
    with pytest.raises(ProductNotFoundError):
        service.find_product("P999")


def test_restock_product(service):
    stock = service.restock_product("P001", 10)

    assert stock == 25
    assert service.find_product("P001").stock == 25


@pytest.mark.parametrize("quantity", [0, -5, 1.5, "abc", True])
def test_invalid_restock_quantity(service, quantity):
    with pytest.raises(InvalidQuantityError):
        service.restock_product("P001", quantity)

    assert service.find_product("P001").stock == 15


def test_sell_product(service):
    total, stock = service.sell_product("P001", 5)

    assert total == 4250.0
    assert stock == 10
    assert service.find_product("P001").stock == 10


def test_sell_all_stock(service):
    total, stock = service.sell_product("P001", 15)

    assert total == 12750.0
    assert stock == 0


def test_insufficient_stock(service):
    with pytest.raises(InsufficientStockError):
        service.sell_product("P001", 20)

    assert service.find_product("P001").stock == 15


@pytest.mark.parametrize("quantity", [0, -5, 1.5, "abc", True])
def test_invalid_sale_quantity(service, quantity):
    with pytest.raises(InvalidQuantityError):
        service.sell_product("P001", quantity)

    assert service.find_product("P001").stock == 15


@pytest.mark.parametrize(
    "product_id, name, stock, price",
    [
        ("", "Monitor", 20, 180.0),
        ("P004", "", 20, 180.0),
        ("P004", "Monitor", -10, 180.0),
        ("P004", "Monitor", 1.5, 180.0),
        ("P004", "Monitor", True, 180.0),
        ("P004", "Monitor", 20, -180.0),
        ("P004", "Monitor", 20, 0),
        ("P004", "Monitor", 20, float("nan")),
        ("P004", "Monitor", 20, float("inf")),
        ("P004", "Monitor", 20, "abc"),
        ("P004", "Monitor", 20, True)
    ]
)
def test_invalid_product(service, product_id, name, stock, price):
    with pytest.raises(InvalidProductError):
        service.add_product(product_id, name, stock, price)

    assert len(service.list_products()) == 3