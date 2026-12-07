"""Создание схемы БД «Чудо Обувь». Совместимо с Python 3.8+."""
from pathlib import Path
import sqlite3

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_DIR = ROOT_DIR / "db"
DB_DIR.mkdir(exist_ok=True)
DB_PATH = DB_DIR / "shoe_store.sqlite"

DDL = [
    # Роли пользователей.
    """CREATE TABLE roles (
        role_id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_name TEXT NOT NULL UNIQUE
    )""",
    # Размеры обуви.
    """CREATE TABLE sizes (
        size_id INTEGER PRIMARY KEY AUTOINCREMENT,
        size_value REAL NOT NULL UNIQUE CHECK (size_value > 20 AND size_value < 50)
    )""",
    # Каталог моделей обуви.
    """CREATE TABLE products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT NOT NULL CHECK (length(trim(product_name)) > 0),
        category TEXT NOT NULL,
        brand TEXT NOT NULL,
        description TEXT,
        image_path TEXT NOT NULL,
        price REAL NOT NULL CHECK (price > 0 AND price < 1000000)
    )""",
    # Пользователи системы.
    """CREATE TABLE users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        last_name TEXT NOT NULL,
        first_name TEXT NOT NULL,
        middle_name TEXT,
        login TEXT NOT NULL UNIQUE CHECK (length(login) >= 3 AND length(login) <= 20),
        role_id INTEGER NOT NULL,
        FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE RESTRICT
    )""",
    # Остаток конкретной модели конкретного размера.
    """CREATE TABLE stock_items (
        stock_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        size_id INTEGER NOT NULL,
        quantity_available INTEGER NOT NULL DEFAULT 0 CHECK (quantity_available >= 0),
        UNIQUE (product_id, size_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT,
        FOREIGN KEY (size_id) REFERENCES sizes(size_id) ON DELETE RESTRICT
    )""",
    # Заказы покупателей.
    """CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        order_date TEXT NOT NULL DEFAULT (CURRENT_DATE)
            CHECK (date(order_date) IS NOT NULL AND date(order_date) = order_date),
        status TEXT NOT NULL DEFAULT 'new',
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE RESTRICT
    )""",
    # Состав заказа; цена фиксируется на момент покупки.
    """CREATE TABLE order_items (
        order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        stock_item_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        price REAL NOT NULL CHECK (price > 0),
        FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
        FOREIGN KEY (stock_item_id) REFERENCES stock_items(stock_item_id) ON DELETE RESTRICT
    )""",
]

INDEXES = [
    "CREATE INDEX idx_users_role_id ON users(role_id)",
    "CREATE INDEX idx_orders_user_id ON orders(user_id)",
    "CREATE INDEX idx_orders_order_date ON orders(order_date)",
    "CREATE INDEX idx_products_category ON products(category)",
    "CREATE INDEX idx_products_brand ON products(brand)",
    "CREATE INDEX idx_stock_items_product_id ON stock_items(product_id)",
    "CREATE INDEX idx_stock_items_size_id ON stock_items(size_id)",
    "CREATE INDEX idx_order_items_order_id ON order_items(order_id)",
    "CREATE INDEX idx_order_items_stock_item_id ON order_items(stock_item_id)",
]

def get_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = get_connection()
    try:
        for statement in DDL:
            conn.execute(statement)
        for statement in INDEXES:
            conn.execute(statement)
        conn.commit()
    finally:
        conn.close()
    print("База данных создана:", DB_PATH)

if __name__ == "__main__":
    init_db()
