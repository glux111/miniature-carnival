# Проверка целостности данных — работа №3

В `src/db_test_constraints.py` предусмотрены негативные проверки: отрицательная цена, пустое название, отрицательный остаток, нулевое количество в заказе, короткий логин, недопустимый размер, несуществующая роль и попытки удалить используемые записи. Ожидаемый результат — отказ SQLite.

Стратегии внешних ключей:
- `users.role_id` → `roles.role_id`: ON DELETE RESTRICT;
- `orders.user_id` → `users.user_id`: ON DELETE RESTRICT;
- `stock_items.product_id` → `products.product_id`: ON DELETE RESTRICT;
- `stock_items.size_id` → `sizes.size_id`: ON DELETE RESTRICT;
- `order_items.order_id` → `orders.order_id`: ON DELETE CASCADE;
- `order_items.stock_item_id` → `stock_items.stock_item_id`: ON DELETE RESTRICT.

Для подтверждения фактического результата запустить `python src/db_test_constraints.py`.
