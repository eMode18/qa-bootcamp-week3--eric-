"""API tests for GET /products on the Practice Software Testing API.

These only read data, so they need no cleanup.
"""

import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}


def test_get_products_returns_200_and_positive_total():
    response = requests.get(f"{BASE_URL}/products", headers=HEADERS, timeout=10)

    assert response.status_code == 200
    total = response.json()["total"]
    # Don't hard-code the count: the catalogue changes
    assert isinstance(total, int)
    assert total > 0


def test_first_product_has_name_and_price():
    response = requests.get(f"{BASE_URL}/products", headers=HEADERS, timeout=10)

    assert response.status_code == 200
    first_product = response.json()["data"][0]
    assert isinstance(first_product["name"], str) and first_product["name"].strip()
    assert isinstance(first_product["price"], (int, float))
    assert first_product["price"] > 0
