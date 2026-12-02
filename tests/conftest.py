"""Shared fixtures.

Code before `yield` is setup. Code after `yield` is cleanup: it runs when the
test finishes, whether the test passed or failed.
"""

import sqlite3
from pathlib import Path

import pytest
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
# Without this header the API answers a validation error with a redirect,
# which requests follows to a 404 page instead of returning the real 422.
HEADERS = {"Accept": "application/json"}

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"


@pytest.fixture
def cart():
    """Create a cart, give the test its id, and delete the cart afterwards."""
    response = requests.post(f"{BASE_URL}/carts", headers=HEADERS, timeout=10)
    assert response.status_code == 201, f"Could not create a cart: {response.status_code} {response.text}"
    cart_id = response.json()["id"]

    yield cart_id

    requests.delete(f"{BASE_URL}/carts/{cart_id}", headers=HEADERS, timeout=10)


@pytest.fixture
def db():
    """Open data/shop.db read-only, give the test the connection, and close it afterwards."""
    # mode=ro: the database can't be changed from the tests, even by mistake
    connection = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)

    yield connection

    connection.close()
