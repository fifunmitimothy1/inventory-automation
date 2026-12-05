from dataclasses import dataclass


@dataclass
class Product:
    id: str
    name: str
    stock: int
    price: float

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "stock": self.stock,
            "price": self.price
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            stock=data["stock"],
            price=data["price"]
        )