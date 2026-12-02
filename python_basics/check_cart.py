"""Check whether a cart still exists on the Practice Software Testing API.

Usage:  python python_basics/check_cart.py <cart_id>

Used to prove the `cart` fixture cleans up: after a test fails, its cart
should be gone, so this should print 404.
"""

import sys

import requests

if len(sys.argv) != 2:
    print("Usage: python python_basics/check_cart.py <cart_id>")
    sys.exit(1)

cart_id = sys.argv[1]
response = requests.get(
    f"https://api.practicesoftwaretesting.com/carts/{cart_id}",
    headers={"Accept": "application/json"},
    timeout=10,
)

print(f"GET /carts/{cart_id}")
print(f"Response: {response.text[:100]}")
if response.status_code == 404:
    print("Status: 404 -> cart is gone, cleanup worked")
elif response.status_code == 200:
    print("Status: 200 -> cart still exists, cleanup did NOT run")
else:
    print(f"Status: {response.status_code} -> unexpected, check the id and your connection")
