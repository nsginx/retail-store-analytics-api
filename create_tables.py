import sqlite3
from pathlib import Path

DEFAULT_DB = "retail.db"

CREATE_CUSTOMERS = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    city TEXT,
    state TEXT,
    signup_date DATE
);
"""

CREATE_PRODUCTS = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL
);
"""

CREATE_STORES = """
CREATE TABLE IF NOT EXISTS stores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    city TEXT,
    state TEXT,
    region TEXT
);
"""

CREATE_ORDERS = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    store_id INTEGER,
    order_date DATE,
    total_amount REAL,
    status TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(id),
    FOREIGN KEY(store_id) REFERENCES stores(id)
);
"""

CREATE_ORDER_ITEMS = """
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(product_id) REFERENCES products(id)
);
"""


def create_tables(db_path: str = DEFAULT_DB) -> None:
    """Create the database file and all tables (if they don't exist)."""
    db_file = Path(db_path)
    conn = sqlite3.connect(db_file)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    cur.executescript(CREATE_CUSTOMERS)
    cur.executescript(CREATE_PRODUCTS)
    cur.executescript(CREATE_STORES)
    cur.executescript(CREATE_ORDERS)
    cur.executescript(CREATE_ORDER_ITEMS)

    conn.commit()
    conn.close()
    print(f"Created (or verified) tables in {db_file.resolve()}")


if __name__ == "__main__":
    create_tables(DEFAULT_DB)