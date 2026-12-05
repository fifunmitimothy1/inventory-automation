import pytest

from inventory.models import Product
from inventory.service import InventoryService
from inventory.repository import InventoryRepository
from inventory.exceptions import (
    RepositoryError,
    InsufficientStockError
)

from main import execute_transaction


@pytest.fixture
def service():
    products = [
        Product("P001", "Laptop", 15, 850.0),
        Product("P002", "Keyboard", 30, 45.0),
        Product("P003", "Mouse", 50, 25.0)
    ]

    return InventoryService(products)


@pytest.fixture
def repository(tmp_path, service):
    file_path = tmp_path / "products.json"

    repository = InventoryRepository(file_path)

    repository.save(service.list_products())

    return repository


@pytest.fixture
def failed_repository(repository, monkeypatch):

    def fail_save(products):
        raise RepositoryError("Simulated save failure")

    monkeypatch.setattr(repository, "save", fail_save)

    return repository


def test_successful_add_transaction(service, repository):
    product = execute_transaction(
        service,
        repository,
        lambda: service.add_product(
            "P004", "Monitor", 20, 180.0
        )
    )

    assert product.id == "P004"
    assert len(service.list_products()) == 4
    assert len(repository.load()) == 4


def test_successful_restock_transaction(service, repository):
    stock = execute_transaction(
        service,
        repository,
        lambda: service.restock_product("P001", 10)
    )

    assert stock == 25
    assert service.find_product("P001").stock == 25
    assert repository.load()[0].stock == 25


def test_successful_sale_transaction(service, repository):
    total, stock = execute_transaction(
        service,
        repository,
        lambda: service.sell_product("P001", 5)
    )

    assert total == 4250.0
    assert stock == 10
    assert service.find_product("P001").stock == 10
    assert repository.load()[0].stock == 10


def test_failed_add_transaction(service, failed_repository):
    with pytest.raises(RepositoryError):
        execute_transaction(
            service,
            failed_repository,
            lambda: service.add_product(
                "P004", "Monitor", 20, 180.0
            )
        )

    assert len(service.list_products()) == 3
    assert len(failed_repository.load()) == 3


def test_failed_restock_transaction(
    service, failed_repository
):
    with pytest.raises(RepositoryError):
        execute_transaction(
            service,
            failed_repository,
            lambda: service.restock_product("P001", 10)
        )

    assert service.find_product("P001").stock == 15
    assert failed_repository.load()[0].stock == 15


def test_failed_sale_transaction(service, failed_repository):
    with pytest.raises(RepositoryError):
        execute_transaction(
            service,
            failed_repository,
            lambda: service.sell_product("P001", 5)
        )

    assert service.find_product("P001").stock == 15
    assert failed_repository.load()[0].stock == 15


def test_invalid_transaction(service, repository):
    with pytest.raises(InsufficientStockError):
        execute_transaction(
            service,
            repository,
            lambda: service.sell_product("P001", 100)
        )

    assert service.find_product("P001").stock == 15
    assert repository.load()[0].stock == 15