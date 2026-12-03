"""Cart API tests. Each test gets a fresh cart from the `cart` fixture in conftest.py,
and the fixture deletes the cart afterwards, even if the test fails."""

import requests

from conftest import BASE_URL, HEADERS


def get_first_product_id():
    response = requests.get(f"{BASE_URL}/products", headers=HEADERS, timeout=10)
    assert response.status_code == 200
    # The product list is under "data"; ids change when the demo site is reset, so don't hard-code one
    return response.json()["data"][0]["id"]


def test_adding_a_product_works(cart):
    print(f"cart id: {cart}")
    product_id = get_first_product_id()

    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id, "quantity": 1},
        headers=HEADERS,
        timeout=10,
    )
    assert response.status_code == 200
    assert response.json()["result"] == "item added or updated"

    cart_response = requests.get(f"{BASE_URL}/carts/{cart}", headers=HEADERS, timeout=10)
    assert cart_response.status_code == 200
    product_ids_in_cart = [item["product_id"] for item in cart_response.json()["cart_items"]]
    assert product_id in product_ids_in_cart


def test_missing_quantity_is_rejected(cart):
    print(f"cart id: {cart}")
    product_id = get_first_product_id()

    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id},
        headers=HEADERS,
        timeout=10,
    )
    assert response.status_code == 422
    assert "quantity" in response.json()["message"].lower()
