import json
import math
from pathlib import Path

from inventory.models import Product
from inventory.exceptions import RepositoryError


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "products.json"
)


class InventoryRepository:

    def __init__(self, file_path=DATA_FILE):
        self.file_path = Path(file_path)

    def validate_product(self, product):
        if not isinstance(product, Product):
            raise ValueError("Invalid product object.")

        if not isinstance(product.id, str) or not product.id.strip():
            raise ValueError("Product ID cannot be empty.")

        if not isinstance(product.name, str) or not product.name.strip():
            raise ValueError("Product name cannot be empty.")

        if type(product.stock) is not int or product.stock < 0:
            raise ValueError("Invalid stock quantity.")

        if (
            isinstance(product.price, bool)
            or not isinstance(product.price, (int, float))
            or not math.isfinite(product.price)
            or product.price <= 0
        ):
            raise ValueError("Invalid product price.")

    def validate_products(self, products):
        seen_ids = set()

        for product in products:
            self.validate_product(product)

            product_id = product.id.strip().upper()

            if product_id in seen_ids:
                raise ValueError(
                    f"Duplicate product ID: {product_id}"
                )

            seen_ids.add(product_id)

    def load(self):
        try:
            with self.file_path.open(
                "r", encoding="utf-8"
            ) as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError(
                    "Inventory data must contain a list."
                )

            products = [
                Product.from_dict(item)
                for item in data
            ]

            self.validate_products(products)

            return products

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            OverflowError
        ) as error:
            raise RepositoryError(
                f"Unable to load inventory: {error}"
            ) from error

    def save(self, products):
        temporary_file = self.file_path.with_suffix(".tmp")

        try:
            self.validate_products(products)

            self.file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            data = [
                product.to_dict()
                for product in products
            ]

            with temporary_file.open(
                "w", encoding="utf-8"
            ) as file:
                json.dump(
                    data,
                    file,
                    indent=4,
                    allow_nan=False
                )

            temporary_file.replace(self.file_path)

        except (
            OSError,
            ValueError,
            TypeError,
            OverflowError
        ) as error:
            raise RepositoryError(
                f"Unable to save inventory: {error}"
            ) from error

        finally:
            try:
                temporary_file.unlink(missing_ok=True)
            except OSError:
                pass