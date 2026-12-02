"""Data-quality tests on data/shop.db, using the queries from sql/data-quality.sql.

Each test asserts that its query finds no rows that break the rule.
Some of these FAIL ON PURPOSE: the database really does contain bad data,
so a failure here is a data problem the tests have found, not a broken test.
"""


def test_every_order_has_a_customer(db):
    rows = db.execute(
        """
        SELECT o.id, o.customer_id, o.status, o.total
        FROM orders o
        LEFT JOIN customers c ON c.id = o.customer_id
        WHERE c.id IS NULL
        """
    ).fetchall()
    assert rows == [], f"{len(rows)} orders belong to customers that don't exist: {rows}"


def test_no_two_customers_share_an_email(db):
    rows = db.execute(
        """
        SELECT LOWER(TRIM(email)), COUNT(*)
        FROM customers
        GROUP BY LOWER(TRIM(email))
        HAVING COUNT(*) > 1
        """
    ).fetchall()
    assert rows == [], f"{len(rows)} email addresses are shared by more than one customer: {rows}"


def test_every_order_item_has_quantity_of_at_least_1(db):
    rows = db.execute(
        """
        SELECT id, order_id, product_id, quantity
        FROM order_items
        WHERE quantity < 1 OR quantity IS NULL
        """
    ).fetchall()
    assert rows == [], f"{len(rows)} order items have a quantity below 1: {rows}"


def test_no_product_has_negative_stock(db):
    rows = db.execute("SELECT id, name, stock FROM products WHERE stock < 0").fetchall()
    assert rows == [], f"{len(rows)} products have negative stock: {rows}"


def test_every_order_has_at_least_one_item(db):
    rows = db.execute(
        """
        SELECT o.id, o.status, o.total
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.id
        WHERE oi.id IS NULL
        """
    ).fetchall()
    assert rows == [], f"{len(rows)} orders have no items: {rows}"
