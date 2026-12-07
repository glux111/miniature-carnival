# Отчёт о финальном DDL — работа №3

Финальный DDL расположен в `src/db_init.py`, экспорт схемы — в `db/schema.sql`. Скрипт создаёт семь таблиц в порядке зависимостей: roles и sizes, products и users, stock_items, orders, order_items; затем создаёт индексы. Включена ссылочная целостность `PRAGMA foreign_keys = ON`. Реализованы PRIMARY KEY, FOREIGN KEY, NOT NULL, UNIQUE, DEFAULT и CHECK.
