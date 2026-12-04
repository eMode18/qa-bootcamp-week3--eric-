"""Data-quality tests on data/shop.db, using the queries from sql/data-quality.sql.

Each test asserts that its query finds no rows that break the rule.
Four of these are known data defects, marked xfail(strict=True): the database
really does contain bad data. strict=True means that if one starts passing
(the data was fixed), the run fails so the mark gets removed.
"""

import pytest


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="Known data defect: orders 1, 24 and 48 point at customer ids 9003, 9002 and 9001, which don't exist (customer ids are 1-30). Found by this LEFT JOIN query on Tuesday.")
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="Known data defect: neema.achola@example.com is used by customers 6 and 22, and faraji.bello@example.com by customers 10 and 29. Found by the GROUP BY email query on Tuesday.")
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="Known data defect: order items 77 and 135 have quantity 0, item 110 has -2 and item 130 has -1. Found by the quantity < 1 query on Tuesday.")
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="Known data defect: orders 11 (shipped) and 36 (pending) have no order_items rows and a total of 0.00. Found by the LEFT JOIN order_items query on Tuesday.")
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
