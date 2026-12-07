# Финальные ограничения — работа №3

| Таблица | Поле | Ограничение | Обоснование |
|---|---|---|---|
| products | product_name | NOT NULL, CHECK (length(trim(product_name)) > 0) | название обязательно и не пустое |
| products | price | CHECK (price > 0 AND price < 1000000) | разумный положительный диапазон цены |
| stock_items | quantity_available | DEFAULT 0, CHECK (quantity_available >= 0) | остаток неотрицательный |
| order_items | quantity | CHECK (quantity > 0) | в заказе хотя бы одна пара |
| order_items | price | CHECK (price > 0) | цена положительная |
| users | login | UNIQUE, CHECK (length(login) >= 3 AND length(login) <= 20) | уникальный логин длиной 3–20 |
| sizes | size_value | CHECK (size_value > 20 AND size_value < 50) | допустимый диапазон обувных размеров |
| orders | order_date | DEFAULT CURRENT_DATE, CHECK (date(order_date) IS NOT NULL AND date(order_date) = order_date) | корректная дата ISO 8601 |

Также используются первичные ключи, NOT NULL, UNIQUE и внешние ключи.
