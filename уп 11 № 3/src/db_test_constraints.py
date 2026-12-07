"""Проверка CHECK, UNIQUE, NOT NULL, FOREIGN KEY и стратегий удаления."""
from db_init import get_connection

def expect_failure(conn, label, sql, params=()):
    try:
        conn.execute(sql, params)
        print("[ОШИБКА] Ограничение не сработало:", label)
        return False
    except Exception as exc:
        print("[OK] Ограничение сработало:", label, "-", exc.__class__.__name__)
        return True

def run_tests():
    conn = get_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    passed = 0
    total = 0
    try:
        # Каждый негативный тест выполняется внутри savepoint и откатывается.
        tests = [
            ("UNIQUE login", "INSERT INTO users(last_name, first_name, login, role_id) VALUES ('Тест', 'Тест', 'admin', 1)", ()),
            ("NOT NULL last_name", "INSERT INTO users(last_name, first_name, login, role_id) VALUES (NULL, 'Тест', 'testnull', 1)", ()),
            ("CHECK product price", "INSERT INTO products(product_name, category, brand, image_path, price) VALUES ('Bad', 'x', 'x', 'x', -100)", ()),
            ("CHECK product name", "INSERT INTO products(product_name, category, brand, image_path, price) VALUES ('   ', 'x', 'x', 'x', 100)", ()),
            ("CHECK stock quantity", "INSERT INTO stock_items(product_id, size_id, quantity_available) VALUES (1, 2, -5)", ()),
            ("CHECK order item quantity", "INSERT INTO order_items(order_id, stock_item_id, quantity, price) VALUES (1, 2, 0, 100)", ()),
            ("CHECK login length", "INSERT INTO users(last_name, first_name, login, role_id) VALUES ('Тест', 'Тест', 'ab', 1)", ()),
            ("CHECK size range", "INSERT INTO sizes(size_value) VALUES (100)", ()),
            ("FOREIGN KEY role", "INSERT INTO users(last_name, first_name, login, role_id) VALUES ('Тест', 'Тест', 'badrole', 999)", ()),
            ("RESTRICT role deletion", "DELETE FROM roles WHERE role_id = 1", ()),
            ("RESTRICT user deletion", "DELETE FROM users WHERE user_id = 3", ()),
            ("RESTRICT product deletion", "DELETE FROM products WHERE product_id = 1", ()),
        ]
        for label, sql, params in tests:
            total += 1
            conn.execute("SAVEPOINT one_test")
            ok = expect_failure(conn, label, sql, params)
            conn.execute("ROLLBACK TO one_test")
            conn.execute("RELEASE one_test")
            passed += int(ok)

        # CASCADE: отдельный тестовый заказ, затем удаление.
        total += 1
        conn.execute("SAVEPOINT cascade_test")
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO orders(user_id, status) VALUES (3, 'test')")
            test_order_id = cur.lastrowid
            cur.execute("INSERT INTO order_items(order_id, stock_item_id, quantity, price) VALUES (?, 2, 1, 5990)",
                        (test_order_id,))
            before = cur.execute("SELECT COUNT(*) FROM order_items WHERE order_id = ?", (test_order_id,)).fetchone()[0]
            cur.execute("DELETE FROM orders WHERE order_id = ?", (test_order_id,))
            after = cur.execute("SELECT COUNT(*) FROM order_items WHERE order_id = ?", (test_order_id,)).fetchone()[0]
            ok = before == 1 and after == 0
            print("[OK]" if ok else "[ОШИБКА]", "ON DELETE CASCADE")
            passed += int(ok)
        finally:
            conn.execute("ROLLBACK TO cascade_test")
            conn.execute("RELEASE cascade_test")
        print("ИТОГО: {}/{} проверок пройдено".format(passed, total))
        return passed == total
    finally:
        conn.close()

if __name__ == "__main__":
    if not run_tests():
        raise SystemExit(1)
