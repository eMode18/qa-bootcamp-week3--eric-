"""Capstone, area B: data integrity rules for data/shop.db.

Every rule below is one I wrote myself after looking at the tables. Each
query returns the rows that BREAK the rule, so no rows means the rule holds.
The db fixture (tests/conftest.py) opens shop.db read-only.
"""

import sqlite3

import pytest

RULES = [
    pytest.param(
        """
        SELECT o.id, o.total, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS items_total
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.id, o.total
        HAVING ABS(o.total - SUM(oi.quantity * oi.unit_price)) > 0.01
        """,
        id="R1_order_total_equals_items_total",
        marks=pytest.mark.xfail(
            strict=True,
            raises=AssertionError,  # a SQL typo raises a different error and is NOT hidden
            reason="Known data defect: order 57 has total 477.90 but its items add up "
                   "to 467.90 (10.00 too much). Found by this query, same as Tuesday's "
                   "stretch check in sql/data-quality.sql.",
        ),
    ),
    pytest.param(
        """
        SELECT oi.id, oi.product_id
        FROM order_items oi
        LEFT JOIN products p ON p.id = oi.product_id
        WHERE p.id IS NULL
        """,
        id="R2_every_item_has_a_real_product",
    ),
    pytest.param(
        """
        SELECT oi.id, oi.order_id
        FROM order_items oi
        LEFT JOIN orders o ON o.id = oi.order_id
        WHERE o.id IS NULL
        """,
        id="R3_every_item_has_a_real_order",
    ),
    pytest.param(
        """
        SELECT id, status
        FROM orders
        WHERE status NOT IN ('pending', 'shipped', 'delivered', 'cancelled')
        """,
        id="R4_order_status_is_a_known_value",
    ),
    pytest.param(
        """
        SELECT o.id, o.created_at, c.created_at
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        WHERE o.created_at < c.created_at
        """,
        id="R5_no_order_before_customer_existed",
    ),
    pytest.param(
        "SELECT id, name, price FROM products WHERE price <= 0",
        id="R6_every_product_price_above_zero",
    ),
]


@pytest.mark.parametrize("query", RULES)
def test_data_rule_holds(db, query):
    broken_rows = db.execute(query).fetchall()
    assert broken_rows == [], f"{len(broken_rows)} rows break this rule: {broken_rows}"


# Proof that the rule queries are not empty for the wrong reason (a typo or a
# bad join would also return no rows). Each probe is a rule query with its
# condition turned around, so it must find rows in a database that has data.
PROBES = [
    pytest.param("SELECT id FROM products WHERE price > 0", id="R6_flipped_finds_priced_products"),
    pytest.param(
        "SELECT oi.id FROM order_items oi JOIN products p ON p.id = oi.product_id",
        id="R2_flipped_finds_items_with_products",
    ),
    pytest.param(
        "SELECT id FROM orders WHERE status IN ('pending', 'shipped', 'delivered', 'cancelled')",
        id="R4_flipped_finds_known_statuses",
    ),
    pytest.param(
        """
        SELECT o.id FROM orders o JOIN customers c ON c.id = o.customer_id
        WHERE o.created_at >= c.created_at
        """,
        id="R5_flipped_finds_orders_after_signup",
    ),
]


@pytest.mark.parametrize("query", PROBES)
def test_rule_query_can_find_rows(db, query):
    assert db.execute(query).fetchall() != [], "the flipped query found nothing, so the rule query may be broken"


def test_database_cannot_be_modified(db):
    """The brief says read only. This proves no test can change shop.db by mistake."""
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        db.execute("UPDATE products SET price = price WHERE id = 1")
