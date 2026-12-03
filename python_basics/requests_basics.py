# requests basics: send a GET to the products API and print what came back.
import requests

response = requests.get("https://api.practicesoftwaretesting.com/products", timeout=10)

print("Status code:", response.status_code)
print("Total products:", response.json()["total"])
