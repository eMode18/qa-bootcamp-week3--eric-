-- Data-quality checks for data/shop.db
-- Each query returns the rows that BREAK its rule. No rows = the rule holds.
-- Read-only: these are all SELECTs. Nothing here changes the database.


-- Rule 1: Every order belongs to a customer that exists.
-- An order whose customer_id has no match in customers is an orphan.
SELECT o.id AS order_id, o.customer_id, o.status, o.total, o.created_at
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
WHERE c.id IS NULL;


-- Rule 2: No two customers share an email address.
-- Compared case- and space-insensitively, so 'A@x.com' and ' a@x.com' count as the same.
SELECT LOWER(TRIM(email)) AS email, COUNT(*) AS customers_with_this_email
FROM customers
GROUP BY LOWER(TRIM(email))
HAVING COUNT(*) > 1;


-- Rule 3: Every order item has a quantity of at least 1.
SELECT id AS order_item_id, order_id, product_id, quantity, unit_price
FROM order_items
WHERE quantity < 1 OR quantity IS NULL;


-- Rule 4: No product has negative stock.
SELECT id AS product_id, name, stock
FROM products
WHERE stock < 0;

-- Proof that Rule 4 returns nothing because the data is clean, not because the query is wrong:
-- move the boundary by one so it includes stock = 0. This must return rows if the query works.
-- SELECT id AS product_id, name, stock FROM products WHERE stock <= 0;   -- returns 2 rows (Hacksaw, Wire Nails)
-- SELECT MIN(stock) FROM products;                                       -- returns 0, so nothing is below 0


-- Rule 5: Every order has at least one item.
SELECT o.id AS order_id, o.customer_id, o.status, o.total
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE oi.id IS NULL;


-- Stretch: an order's total equals the sum of quantity * unit_price across its items.
-- A 0.01 tolerance avoids false alarms from floating-point rounding.
-- Orders with no items are already caught by Rule 5.
SELECT o.id AS order_id,
       o.total,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS items_total,
       ROUND(o.total - SUM(oi.quantity * oi.unit_price), 2) AS difference
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total
HAVING ABS(o.total - SUM(oi.quantity * oi.unit_price)) > 0.01;
