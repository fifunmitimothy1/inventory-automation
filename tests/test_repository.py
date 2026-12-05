import json

import pytest

from inventory.models import Product
from inventory.repository import InventoryRepository
from inventory.exceptions import RepositoryError


@pytest.fixture
def repository(tmp_path):
    file_path = tmp_path / "products.json"
    return InventoryRepository(file_path)


@pytest.fixture
def sample_products():
    return [
        Product("P001", "Laptop", 15, 850.0),
        Product("P002", "Keyboard", 30, 45.0),
        Product("P003", "Mouse", 50, 25.0)
    ]


def test_save_products(repository, sample_products):
    repository.save(sample_products)

    assert repository.file_path.exists()

    with repository.file_path.open(
        "r", encoding="utf-8"
    ) as file:
        data = json.load(file)

    assert len(data) == 3
    assert data[0]["id"] == "P001"
    assert data[0]["name"] == "Laptop"
    assert data[0]["stock"] == 15


def test_load_products(repository, sample_products):
    repository.save(sample_products)

    products = repository.load()

    assert len(products) == 3
    assert isinstance(products[0], Product)
    assert products[0].id == "P001"
    assert products[0].price == 850.0


def test_save_and_load_round_trip(repository, sample_products):
    repository.save(sample_products)

    loaded_products = repository.load()

    assert loaded_products == sample_products


def test_update_existing_inventory(repository, sample_products):
    repository.save(sample_products)

    products = repository.load()
    products[0].stock = 25

    repository.save(products)

    updated_products = repository.load()

    assert updated_products[0].stock == 25


def test_save_empty_inventory(repository):
    repository.save([])

    assert repository.load() == []


def test_missing_file(repository):
    with pytest.raises(RepositoryError):
        repository.load()


def test_invalid_json(repository):
    repository.file_path.write_text(
        "This is not valid JSON",
        encoding="utf-8"
    )

    with pytest.raises(RepositoryError):
        repository.load()


def test_invalid_data_structure(repository):
    repository.file_path.write_text(
        '{"id": "P001"}',
        encoding="utf-8"
    )

    with pytest.raises(RepositoryError):
        repository.load()


def test_missing_product_field(repository):
    repository.file_path.write_text(
        '[{"id": "P001", "name": "Laptop"}]',
        encoding="utf-8"
    )

    with pytest.raises(RepositoryError):
        repository.load()


def test_create_missing_directory(tmp_path, sample_products):
    file_path = tmp_path / "new_folder" / "products.json"

    repository = InventoryRepository(file_path)
    repository.save(sample_products)

    assert file_path.exists()
    assert repository.load() == sample_products


def test_temporary_file_removed(repository, sample_products):
    repository.save(sample_products)

    temporary_file = repository.file_path.with_suffix(".tmp")

    assert not temporary_file.exists()


def test_failed_save_preserves_original(
    repository, sample_products
):
    repository.save(sample_products)

    original_content = repository.file_path.read_text(
        encoding="utf-8"
    )

    invalid_products = [
        Product("P004", "Monitor", 20, float("nan"))
    ]

    with pytest.raises(RepositoryError):
        repository.save(invalid_products)

    current_content = repository.file_path.read_text(
        encoding="utf-8"
    )

    assert current_content == original_content


def test_duplicate_ids_on_save(repository):
    products = [
        Product("P001", "Laptop", 15, 850.0),
        Product("p001", "Another Laptop", 10, 900.0)
    ]

    with pytest.raises(RepositoryError):
        repository.save(products)

    assert not repository.file_path.exists()


def test_duplicate_ids_on_load(repository):
    data = [
        {
            "id": "P001",
            "name": "Laptop",
            "stock": 15,
            "price": 850.0
        },
        {
            "id": "p001",
            "name": "Another Laptop",
            "stock": 10,
            "price": 900.0
        }
    ]

    repository.file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    with pytest.raises(RepositoryError):
        repository.load()


@pytest.mark.parametrize(
    "product",
    [
        Product("", "Laptop", 15, 850.0),
        Product("P001", "", 15, 850.0),
        Product("P001", "Laptop", -5, 850.0),
        Product("P001", "Laptop", 1.5, 850.0),
        Product("P001", "Laptop", True, 850.0),
        Product("P001", "Laptop", 15, 0),
        Product("P001", "Laptop", 15, -850.0),
        Product("P001", "Laptop", 15, float("nan")),
        Product("P001", "Laptop", 15, float("inf")),
        Product("P001", "Laptop", 15, "abc"),
        Product("P001", "Laptop", 15, True)
    ]
)
def test_reject_invalid_product_on_save(repository, product):
    with pytest.raises(RepositoryError):
        repository.save([product])


def test_invalid_stock_on_load(repository):
    data = [
        {
            "id": "P001",
            "name": "Laptop",
            "stock": -10,
            "price": 850.0
        }
    ]

    repository.file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    with pytest.raises(RepositoryError):
        repository.load()


def test_cleanup_after_failed_write(
    repository, sample_products, monkeypatch
):
    repository.save(sample_products)

    original_content = repository.file_path.read_text(
        encoding="utf-8"
    )

    def fail_write(data, file, **kwargs):
        file.write("Incomplete data")
        raise OSError("Simulated write failure")

    monkeypatch.setattr(json, "dump", fail_write)

    with pytest.raises(RepositoryError):
        repository.save(sample_products)

    temporary_file = repository.file_path.with_suffix(".tmp")

    assert not temporary_file.exists()

    assert repository.file_path.read_text(
        encoding="utf-8"
    ) == original_content