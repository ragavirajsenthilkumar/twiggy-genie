import requests

API_URL = "http://127.0.0.1:8000"

print("Creating test user...")

response = requests.post(
    f"{API_URL}/api/eval/token",
    json={
        "diet": "veg",
        "allergens": [],
        "city": "Hyderabad",
        "budget": 1000
    },
    timeout=20
)

print("Authentication status:", response.status_code)

response.raise_for_status()

token = response.json()["token"]

headers = {
    "Authorization": f"Bearer {token}"
}

print("\nTesting restaurant search...")

try:

    response = requests.get(
        f"{API_URL}/api/restaurants",
        headers=headers,
        params={
            "city": "Hyderabad",
            "open_only": True,
            "min_rating": 0,
            "veg_only": False,
            "min_price": 0,
            "max_price": 10000
        },
        timeout=20
    )

    print("\nHTTP STATUS:", response.status_code)

    print("\nAPI RESPONSE:")

    print(response.text[:3000])

except Exception as error:

    print("\nREQUEST ERROR:")
    print(str(error))