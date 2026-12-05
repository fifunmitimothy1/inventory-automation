class InventoryError(Exception):
    """Base exception for inventory-related errors."""
    pass


class ProductNotFoundError(InventoryError):
    """Raised when a product cannot be found."""
    pass


class DuplicateProductError(InventoryError):
    """Raised when a product ID already exists."""
    pass


class InvalidProductError(InventoryError):
    """Raised when product information is invalid."""
    pass


class InvalidQuantityError(InventoryError):
    """Raised when a quantity is invalid."""
    pass


class InsufficientStockError(InventoryError):
    """Raised when there is not enough stock."""
    pass


class RepositoryError(InventoryError):
    """Raised when inventory data cannot be loaded or saved."""
    pass