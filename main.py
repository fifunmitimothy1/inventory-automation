from copy import deepcopy

from inventory.repository import InventoryRepository
from inventory.service import InventoryService
from inventory.exceptions import InventoryError


def display_products(products):
    print("-" * 60)
    print(f"{'ID':<10}{'Name':<20}{'Stock':<10}{'Price':>10}")
    print("-" * 60)

    for product in products:
        print(
            f"{product.id:<10}"
            f"{product.name:<20}"
            f"{product.stock:<10}"
            f"${product.price:>9.2f}"
        )

    print("-" * 60)


def execute_transaction(service, repository, operation):
    original_products = deepcopy(service.list_products())

    try:
        result = operation()

        repository.save(service.list_products())

        return result

    except Exception:
        service.products[:] = original_products
        raise


def add_product(service):
    print("\nAdd New Product")

    product_id = input("Enter product ID: ")
    name = input("Enter product name: ")
    stock = int(input("Enter stock quantity: "))
    price = float(input("Enter product price: "))

    return service.add_product(
        product_id, name, stock, price
    )


def search_product(service):
    print("\nSearch Product")

    product_id = input("Enter product ID: ")

    product = service.find_product(product_id)

    display_products([product])


def restock_product(service):
    print("\nRestock Product")

    product_id = input("Enter product ID: ")
    quantity = int(input("Enter quantity to add: "))

    return service.restock_product(product_id, quantity)


def sell_product(service):
    print("\nSell Product")

    product_id = input("Enter product ID: ")
    quantity = int(input("Enter quantity to sell: "))

    return service.sell_product(product_id, quantity)


def main():
    repository = InventoryRepository()

    try:
        products = repository.load()
    except InventoryError as error:
        print(error)
        return

    service = InventoryService(products)

    while True:
        print("\nInventory Management System")
        print("1. View products")
        print("2. Add product")
        print("3. Search product")
        print("4. Restock product")
        print("5. Sell product")
        print("6. Exit")

        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                display_products(service.list_products())

            elif choice == "2":
                execute_transaction(
                    service,
                    repository,
                    lambda: add_product(service)
                )

                print("Product added successfully!")

            elif choice == "3":
                search_product(service)

            elif choice == "4":
                stock = execute_transaction(
                    service,
                    repository,
                    lambda: restock_product(service)
                )

                print("Stock updated successfully!")
                print(f"New stock quantity: {stock}")

            elif choice == "5":
                total, stock = execute_transaction(
                    service,
                    repository,
                    lambda: sell_product(service)
                )

                print("Sale completed successfully!")
                print(f"Total sale amount: ${total:.2f}")
                print(f"Remaining stock: {stock}")

            elif choice == "6":
                print("Goodbye!")
                break

            else:
                print("Invalid option. Please try again.")

        except InventoryError as error:
            print(error)

        except ValueError:
            print("Invalid input. Please enter valid numbers.")


if __name__ == "__main__":
    main()