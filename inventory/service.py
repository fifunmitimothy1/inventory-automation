import math

from inventory.models import Product
from inventory.exceptions import (
    ProductNotFoundError,
    DuplicateProductError,
    InvalidProductError,
    InvalidQuantityError,
    InsufficientStockError
)


class InventoryService:

    def __init__(self, products):
        self.products = products

    def list_products(self):
        return self.products

    def find_product(self, product_id):
        product_id = product_id.strip().upper()

        for product in self.products:
            if product.id == product_id:
                return product

        raise ProductNotFoundError("Product not found.")

    def add_product(self, product_id, name, stock, price):
        product_id = product_id.strip().upper()
        name = name.strip()

        if not product_id:
            raise InvalidProductError(
                "Product ID cannot be empty."
            )

        for product in self.products:
            if product.id == product_id:
                raise DuplicateProductError(
                    "Product ID already exists."
                )

        if not name:
            raise InvalidProductError(
                "Product name cannot be empty."
            )

        if type(stock) is not int or stock < 0:
            raise InvalidProductError(
                "Stock must be a nonnegative whole number."
            )

        if (
            isinstance(price, bool)
            or not isinstance(price, (int, float))
            or not math.isfinite(price)
            or price <= 0
        ):
            raise InvalidProductError(
                "Price must be a valid positive number."
            )

        product = Product(
            id=product_id,
            name=name,
            stock=stock,
            price=price
        )

        self.products.append(product)

        return product

    def restock_product(self, product_id, quantity):
        product = self.find_product(product_id)

        if type(quantity) is not int or quantity <= 0:
            raise InvalidQuantityError(
                "Quantity must be a positive whole number."
            )

        product.stock += quantity

        return product.stock

    def sell_product(self, product_id, quantity):
        product = self.find_product(product_id)

        if type(quantity) is not int or quantity <= 0:
            raise InvalidQuantityError(
                "Quantity must be a positive whole number."
            )

        if quantity > product.stock:
            raise InsufficientStockError(
                "Insufficient stock."
            )

        product.stock -= quantity

        total = quantity * product.price

        return total, product.stock