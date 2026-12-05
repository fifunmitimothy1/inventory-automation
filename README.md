# Inventory Management System

A command-line inventory management application built with Python.
The application allows users to manage products, track stock
quantities, process sales, and store inventory data permanently
using JSON.

## Features

- View all available products.
- Add new products to the inventory.
- Search for products using their unique IDs.
- Restock existing products.
- Process product sales.
- Calculate total sale amounts.
- Prevent duplicate product IDs.
- Validate product information and quantities.
- Prevent sales that exceed available stock.
- Save inventory data permanently.
- Restore previous inventory when saving fails.
- Handle invalid or corrupted inventory files.
- Automated testing with pytest.

## Technologies

- Python 3.13
- pytest
- JSON
- Git
- Visual Studio Code

## Project Structure

```text
Workada-Inventory/
├── .vscode/
│   ├── launch.json
│   └── settings.json
├── data/
│   └── products.json
├── inventory/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── models.py
│   ├── repository.py
│   └── service.py
├── tests/
│   ├── test_inventory.py
│   ├── test_repository.py
│   └── test_transactions.py
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

## Installation

Open the project folder in Visual Studio Code.

Create a Python virtual environment:

```cmd
python -m venv .venv
```

Activate the virtual environment on Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Install the required dependencies:

```cmd
python -m pip install -r requirements.txt
```

## Running the Application

Run the following command:

```cmd
python main.py
```

The application displays the following menu:

```text
Inventory Management System

1. View products
2. Add product
3. Search product
4. Restock product
5. Sell product
6. Exit
```

Enter the number corresponding to the operation you want
to perform.

## Application Architecture

The application is divided into separate modules to improve
readability, maintainability, and testing.

### main.py

Handles user interaction, menu navigation, displaying
products, and transaction management.

### models.py

Defines the Product data model and converts product
information between Python objects and dictionaries.

### service.py

Contains inventory business logic, including product
creation, searching, restocking, sales, and input validation.

### repository.py

Handles loading, validating, and saving inventory data.
It uses a temporary file to protect existing inventory data
during the saving process.

### exceptions.py

Defines custom exceptions for inventory-related errors.

## Data Storage

Inventory records are stored in:

```text
data/products.json
```

Each product contains the following information:

```json
{
    "id": "P001",
    "name": "Laptop",
    "stock": 20,
    "price": 850.0
}
```

Inventory changes are saved automatically after successful
product additions, restocking operations, and sales.

## Transaction Recovery

Before modifying the inventory, the application creates
a copy of its current state.

If saving fails, the previous inventory state is restored.
This helps maintain consistency between the inventory in
memory and the saved JSON file.

## Automated Testing

The project contains 65 automated test cases.

| Test Category | Test Cases |
| --- | ---: |
| Inventory operations | 31 |
| Repository operations | 27 |
| Transaction recovery | 7 |
| Total | 65 |

Run the complete test suite:

```cmd
python -m pytest -v
```

Run individual test files:

```cmd
python -m pytest tests/test_inventory.py -v
python -m pytest tests/test_repository.py -v
python -m pytest tests/test_transactions.py -v
```

Tests use sample inventory records and temporary files
instead of modifying the actual inventory.

## VS Code Debugging

The project includes two debugger configurations:

- Debug Inventory Application
- Debug Inventory Tests

To start debugging:

1. Open the Run and Debug panel.
2. Select the appropriate debugging configuration.
3. Set a breakpoint in the Python code.
4. Press F5 to launch the debugger.
5. Inspect variables and execute instructions using F10.

## Limitations

- The application uses a command-line interface.
- Inventory data is stored locally in a JSON file.
- The application is designed for single-user operation.
- Concurrent inventory updates are not supported.

## Future Improvements

- Add product editing and deletion.
- Generate inventory reports.
- Track sales history.
- Introduce a database for data storage.
- Create a graphical user interface.