"""Автоматическая проверка имён таблиц и полей SQLite."""
import re
from db_init import get_connection

RESERVED = {"select", "from", "where", "order", "group", "table", "index", "column", "insert", "update", "delete"}

def get_tables(conn):
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    return [row[0] for row in rows]

def get_columns(conn, table_name):
    safe_name = table_name.replace('"', '""')
    rows = conn.execute('PRAGMA table_info("{}")'.format(safe_name)).fetchall()
    return [row[1] for row in rows]

def check_name(name):
    errors = []
    if not name or not name[0].isalpha() or not name[0].isascii():
        errors.append("имя должно начинаться с латинской буквы")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name or ""):
        errors.append("только строчные латинские буквы, цифры и _")
    if name in RESERVED:
        errors.append("зарезервированное слово SQL")
    return errors

def check_database():
    conn = get_connection()
    try:
        problems = []
        for table in get_tables(conn):
            for name in [table] + get_columns(conn, table):
                errors = check_name(name)
                if errors:
                    problems.append((table, name, errors))
        if problems:
            for table, name, errors in problems:
                print("[ОШИБКА] {}.{}: {}".format(table, name, "; ".join(errors)))
        else:
            print("[OK] Все имена таблиц и полей соответствуют правилам.")
        return not problems
    finally:
        conn.close()

if __name__ == "__main__":
    if not check_database():
        raise SystemExit(1)
