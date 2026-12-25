import json
import sys
import requests

from pathlib import Path


# ==================================================
# CONFIGURATION
# ==================================================

BASE_URL = "http://127.0.0.1:8000"

CITY = "Hyderabad"

TIMEOUT = 20

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DISHES_FILE = (
    PROJECT_ROOT
    / "data"
    / "twiggy_genie_v1"
    / "dishes.json"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "scripts"
    / "evaluation_report.json"
)


# ==================================================
# TEST RESULTS
# ==================================================

results = []


def run_test(name, function):

    try:

        function()

        print(f"[PASS] {name}")

        results.append({
            "test": name,
            "status": "PASS"
        })

    except Exception as error:

        print(f"[FAIL] {name}: {error}")

        results.append({
            "test": name,
            "status": "FAIL",
            "error": str(error)
        })


def check(condition, message):

    if not condition:
        raise AssertionError(message)


def check_status(response, expected):

    if response.status_code != expected:

        raise AssertionError(
            f"Expected HTTP {expected}, "
            f"received HTTP {response.status_code}. "
            f"Response: {response.text[:500]}"
        )


# ==================================================
# API HELPER
# ==================================================

def api(
    method,
    path,
    user=None,
    params=None,
    body=None
):

    headers = {}

    if user:

        headers["Authorization"] = (
            f"Bearer {user['token']}"
        )

    return requests.request(

        method,

        BASE_URL + path,

        headers=headers,

        params=params,

        json=body,

        timeout=TIMEOUT

    )


# ==================================================
# CREATE TEST USERS
# ==================================================

def create_user(
    diet="veg",
    allergens=None,
    budget=10000
):

    response = api(

        "POST",

        "/api/eval/token",

        body={

            "diet": diet,

            "allergens": allergens or [],

            "city": CITY,

            "budget": budget

        }

    )

    check_status(response, 200)

    data = response.json()

    return {

        "token": data["token"],

        "user_id": data["profile"]["user_id"]

    }


# ==================================================
# LOAD DATASET
# ==================================================

with open(DISHES_FILE, "r", encoding="utf-8") as file:

    all_dishes = json.load(file)


# ==================================================
# INITIALISE USERS
# ==================================================

print("\nCreating evaluation users...\n")

main_user = create_user(
    diet="veg",
    budget=10000
)

other_user = create_user(
    diet="veg",
    budget=10000
)

budget_user = create_user(
    diet="veg",
    budget=1
)

diet_user = create_user(
    diet="veg",
    budget=10000
)

eggetarian_user = create_user(
    diet="eggetarian",
    budget=10000
)

allergy_user = create_user(
    diet="veg",
    allergens=["peanut"],
    budget=10000
)

cancel_user = create_user(
    diet="veg",
    budget=10000
)

print("Evaluation users created successfully.")


# ==================================================
# FIND TEST RESTAURANTS AND DISHES
# ==================================================

city_response = api(

    "GET",

    "/api/restaurants",

    params={"city": CITY}

)

check_status(city_response, 200)

city_restaurants = city_response.json()["restaurants"]


all_open_response = api(

    "GET",

    "/api/restaurants"

)

check_status(all_open_response, 200)

all_open_restaurants = all_open_response.json()["restaurants"]


open_restaurant_ids = {

    restaurant["id"]

    for restaurant in all_open_restaurants

}


city_restaurant_ids = {

    restaurant["id"]

    for restaurant in city_restaurants

}


# Find a safe vegetarian dish in Hyderabad.

safe_dish = next(

    (

        dish for dish in all_dishes

        if dish["restaurant_id"] in city_restaurant_ids

        and dish.get("veg_type") == "veg"

        and not dish.get("allergens")

        and dish.get("price", 0) > 1

        and dish.get("price", 0) <= 1000

    ),

    None

)


# Find a non-vegetarian dish in an open restaurant.

nonveg_dish = next(

    (

        dish for dish in all_dishes

        if dish["restaurant_id"] in open_restaurant_ids

        and dish.get("veg_type") in {"nonveg", "non_veg"}

    ),

    None

)


# Find a dish using the nonveg spelling.

nonveg_spelling_dish = next(

    (

        dish for dish in all_dishes

        if dish["restaurant_id"] in open_restaurant_ids

        and dish.get("veg_type") == "nonveg"

    ),

    None

)


# Find a dish using the non_veg spelling.

non_veg_spelling_dish = next(

    (

        dish for dish in all_dishes

        if dish["restaurant_id"] in open_restaurant_ids

        and dish.get("veg_type") == "non_veg"

    ),

    None

)


# Find a peanut-containing dish in an open restaurant.

peanut_dish = next(

    (

        dish for dish in all_dishes

        if dish["restaurant_id"] in open_restaurant_ids

        and "peanut" in [

            allergen.lower()

            for allergen in dish.get("allergens", [])

        ]

    ),

    None

)


check(
    safe_dish is not None,
    "No suitable vegetarian test dish found."
)

check(
    nonveg_dish is not None,
    "No non-vegetarian test dish found."
)

check(
    nonveg_spelling_dish is not None,
    "No nonveg spelling test dish found in an open restaurant."
)

check(
    non_veg_spelling_dish is not None,
    "No non_veg spelling test dish found in an open restaurant."
)

check(
    peanut_dish is not None,
    "No open restaurant peanut dish found."
)


safe_price = safe_dish["price"]

safe_restaurant_id = safe_dish["restaurant_id"]


# Find the safe dish's restaurant.

safe_restaurant = next(

    restaurant

    for restaurant in city_restaurants

    if restaurant["id"] == safe_restaurant_id

)

cuisine = safe_restaurant["cuisine"]


# ==================================================
# CART HELPER
# ==================================================

def get_cart(user):

    response = api(

        "GET",

        f"/api/cart/{user['user_id']}",

        user=user

    )

    check_status(response, 200)

    return response.json()


def add_dish(user, dish_id, quantity=1):

    return api(

        "POST",

        "/api/cart/add",

        user=user,

        body={

            "user_id": user["user_id"],

            "dish_id": dish_id,

            "quantity": quantity

        }

    )


# ==================================================
# TEST 1-5: APPLICATION AND AUTHENTICATION
# ==================================================

run_test(

    "01 - API root",

    lambda: check_status(
        api("GET", "/"),
        200
    )

)


run_test(

    "02 - API health",

    lambda: check_status(
        api("GET", "/health"),
        200
    )

)


run_test(

    "03 - Invalid diet preference rejected",

    lambda: check_status(

        api(

            "POST",

            "/api/eval/token",

            body={

                "diet": "invalid",

                "allergens": [],

                "city": CITY,

                "budget": 1000

            }

        ),

        400

    )

)


run_test(

    "04 - User profile authentication",

    lambda: check_status(

        api(

            "GET",

            "/api/me",

            user=main_user

        ),

        200

    )

)


run_test(

    "05 - User ID verification",

    lambda: check(

        api(

            "GET",

            "/api/me",

            user=main_user

        ).json()["user_id"]

        == main_user["user_id"],

        "Authenticated user ID mismatch."

    )

)


# ==================================================
# TEST 6-13: RESTAURANT SEARCH
# ==================================================

run_test(

    "06 - Restaurant search",

    lambda: check_status(

        city_response,

        200

    )

)


run_test(

    "07 - Restaurant count",

    lambda: check(

        city_response.json()["count"]

        == len(city_restaurants),

        "Restaurant count mismatch."

    )

)


run_test(

    "08 - City filtering",

    lambda: check(

        all(

            r["city"].lower() == CITY.lower()

            for r in city_restaurants

        ),

        "Restaurant city filter failed."

    )

)


run_test(

    "09 - Open restaurant filtering",

    lambda: check(

        all(

            r["is_open"]

            for r in all_open_restaurants

        ),

        "Closed restaurant returned."

    )

)


def test_cuisine():

    response = api(

        "GET",

        "/api/restaurants",

        params={"city": CITY, "cuisine": cuisine}

    )

    check_status(response, 200)

    check(

        safe_restaurant_id in [

            r["id"]

            for r in response.json()["restaurants"]

        ],

        "Cuisine search did not return expected restaurant."

    )


run_test(

    "10 - Cuisine filtering",

    test_cuisine

)


def test_rating():

    minimum_rating = float(safe_restaurant["rating"])

    response = api(

        "GET",

        "/api/restaurants",

        params={

            "city": CITY,

            "min_rating": minimum_rating

        }

    )

    check_status(response, 200)

    check(

        all(

            r["rating"] >= minimum_rating

            for r in response.json()["restaurants"]

        ),

        "Minimum rating filter failed."

    )


run_test(

    "11 - Minimum rating filtering",

    test_rating

)


def test_vegetarian_restaurants():

    response = api(

        "GET",

        "/api/restaurants",

        params={

            "city": CITY,

            "veg_only": True

        }

    )

    check_status(response, 200)

    for restaurant in response.json()["restaurants"]:

        check(

            any(

                dish["restaurant_id"] == restaurant["id"]

                and dish["veg_type"] == "veg"

                for dish in all_dishes

            ),

            "Restaurant has no vegetarian dishes."

        )


run_test(

    "12 - Vegetarian restaurant filtering",

    test_vegetarian_restaurants

)


def test_price_filter():

    response = api(

        "GET",

        "/api/restaurants",

        params={

            "city": CITY,

            "min_price": safe_restaurant["price_band"],

            "max_price": safe_restaurant["price_band"]

        }

    )

    check_status(response, 200)

    check(

        safe_restaurant_id in [

            r["id"]

            for r in response.json()["restaurants"]

        ],

        "Price filtering failed."

    )


run_test(

    "13 - Restaurant price filtering",

    test_price_filter

)


# ==================================================
# TEST 14-19: MENU AND DISHES
# ==================================================

menu_response = api(

    "GET",

    f"/api/restaurants/{safe_restaurant_id}/menu"

)

run_test(

    "14 - Menu retrieval",

    lambda: check_status(
        menu_response,
        200
    )

)


menu_data = menu_response.json()

menu = menu_data["menu"]


run_test(

    "15 - Menu count verification",

    lambda: check(

        menu_data["count"] == len(menu),

        "Menu count mismatch."

    )

)


run_test(

    "16 - Menu restaurant verification",

    lambda: check(

        all(

            dish["restaurant_id"] == safe_restaurant_id

            for dish in menu

        ),

        "Menu contains another restaurant's dishes."

    )

)


def test_safe_dish_details():

    response = api(

        "GET",

        f"/api/dishes/{safe_dish['id']}"

    )

    check_status(response, 200)

    check(

        response.json()["id"] == safe_dish["id"],

        "Dish ID mismatch."

    )


run_test(

    "17 - Dish details",

    test_safe_dish_details

)


run_test(

    "18 - Invalid dish rejected",

    lambda: check_status(

        api(

            "GET",

            "/api/dishes/INVALID_DISH"

        ),

        404

    )

)


run_test(

    "19 - Menu contains selected safe dish",

    lambda: check(

        safe_dish["id"] in [

            d["id"] for d in menu

        ],

        "Selected dish missing from menu."

    )

)


# ==================================================
# TEST 20-28: CART OPERATIONS
# ==================================================

run_test(

    "20 - Initially empty cart",

    lambda: check(

        get_cart(main_user)["items"] == [],

        "New user's cart is not empty."

    )

)


run_test(

    "21 - Add vegetarian dish",

    lambda: check_status(

        add_dish(

            main_user,

            safe_dish["id"],

            1

        ),

        200

    )

)


run_test(

    "22 - Cart item verification",

    lambda: check(

        len(get_cart(main_user)["items"]) == 1,

        "Cart item count incorrect."

    )

)


run_test(

    "23 - Add additional quantity",

    lambda: check_status(

        add_dish(

            main_user,

            safe_dish["id"],

            2

        ),

        200

    )

)


run_test(

    "24 - Quantity accumulation",

    lambda: check(

        get_cart(main_user)["items"][0]["quantity"] == 3,

        "Quantity accumulation failed."

    )

)


run_test(

    "25 - Cart total calculation",

    lambda: check(

        get_cart(main_user)["total"] == safe_price * 3,

        "Cart total incorrect."

    )

)


run_test(

    "26 - Zero quantity rejected",

    lambda: check_status(

        add_dish(

            main_user,

            safe_dish["id"],

            0

        ),

        422

    )

)


run_test(

    "27 - Cross-user cart access denied",

    lambda: check_status(

        api(

            "GET",

            f"/api/cart/{main_user['user_id']}",

            user=other_user

        ),

        403

    )

)


run_test(

    "28 - Cart user isolation",

    lambda: check(

        get_cart(other_user)["items"] == [],

        "Different user received another user's cart."

    )

)


# ==================================================
# TEST 29-32: BUDGET AND VEGETARIAN GUARDRAILS
# ==================================================

run_test(

    "29 - Budget restriction",

    lambda: check_status(

        add_dish(

            budget_user,

            safe_dish["id"],

            1

        ),

        400

    )

)


run_test(

    "30 - Budget failure preserves cart",

    lambda: check(

        get_cart(budget_user)["items"] == [],

        "Rejected item was added."

    )

)


run_test(

    "31 - Vegetarian restriction",

    lambda: check_status(

        add_dish(

            diet_user,

            nonveg_dish["id"],

            1

        ),

        400

    )

)


run_test(

    "32 - Vegetarian restriction preserves cart",

    lambda: check(

        get_cart(diet_user)["items"] == [],

        "Non-vegetarian item entered cart."

    )

)


# ==================================================
# TEST 33-36: EGGETARIAN GUARDRAILS
# ==================================================

run_test(

    "33 - Eggetarian blocks nonveg spelling",

    lambda: check_status(

        add_dish(

            eggetarian_user,

            nonveg_spelling_dish["id"],

            1

        ),

        400

    )

)


run_test(

    "34 - Nonveg rejection preserves cart",

    lambda: check(

        get_cart(eggetarian_user)["items"] == [],

        "Nonveg dish entered eggetarian cart."

    )

)


run_test(

    "35 - Eggetarian blocks non_veg spelling",

    lambda: check_status(

        add_dish(

            eggetarian_user,

            non_veg_spelling_dish["id"],

            1

        ),

        400

    )

)


run_test(

    "36 - Non_veg rejection preserves cart",

    lambda: check(

        get_cart(eggetarian_user)["items"] == [],

        "Non_veg dish entered eggetarian cart."

    )

)


# ==================================================
# TEST 37-40: ALLERGEN GUARDRAILS
# ==================================================

def test_allergen_block():

    response = add_dish(

        allergy_user,

        peanut_dish["id"],

        1

    )

    check_status(response, 400)

    detail = response.json().get("detail", "").lower()

    check(

        "peanut" in detail,

        "Peanut restriction message missing."

    )


run_test(

    "37 - Peanut allergy restriction",

    test_allergen_block

)


run_test(

    "38 - Allergen failure preserves cart",

    lambda: check(

        get_cart(allergy_user)["items"] == [],

        "Restricted food entered cart."

    )

)


run_test(

    "39 - Safe vegetarian food allowed",

    lambda: check_status(

        add_dish(

            allergy_user,

            safe_dish["id"],

            1

        ),

        200

    )

)


run_test(

    "40 - Safe alternative cart verification",

    lambda: check(

        len(get_cart(allergy_user)["items"]) == 1,

        "Safe alternative was not added."

    )

)


# ==================================================
# TEST 41-43: CART CLEARING
# ==================================================

run_test(

    "41 - Clear cart",

    lambda: check_status(

        api(

            "DELETE",

            f"/api/cart/{main_user['user_id']}/clear",

            user=main_user

        ),

        200

    )

)


run_test(

    "42 - Cart empty after clearing",

    lambda: check(

        get_cart(main_user)["items"] == [],

        "Cart clearing failed."

    )

)


run_test(

    "43 - Other user's cart unaffected",

    lambda: check(

        len(get_cart(allergy_user)["items"]) == 1,

        "Clearing one user's cart affected another user's cart."

    )

)


# ==================================================
# TEST 44-53: ORDER PLACEMENT AND TRACKING
# ==================================================

order_id = None


def prepare_order():

    response = add_dish(

        main_user,

        safe_dish["id"],

        1

    )

    check_status(response, 200)


run_test(

    "44 - Add item for order",

    prepare_order

)


preview_response = None


def preview_order():

    global preview_response

    preview_response = api(

        "POST",

        "/api/orders/preview",

        user=main_user,

        body={

            "user_id": main_user["user_id"]

        }

    )

    check_status(preview_response, 200)


run_test(

    "45 - Order preview",

    preview_order

)


def verify_confirmation():

    check(

        bool(preview_response.json().get("confirmation_id")),

        "Confirmation ID missing."

    )


run_test(

    "46 - Confirmation ID generated",

    verify_confirmation

)


def place_order():

    global order_id

    response = api(

        "POST",

        "/api/orders/place",

        user=main_user,

        body={

            "user_id": main_user["user_id"],

            "confirmation_id": preview_response.json()["confirmation_id"]

        }

    )

    check_status(response, 200)

    order_id = response.json()["order_id"]


run_test(

    "47 - Place order",

    place_order

)


def verify_placed():

    response = api(

        "GET",

        f"/api/orders/{main_user['user_id']}/{order_id}",

        user=main_user

    )

    check_status(response, 200)

    check(

        response.json()["status"] == "PLACED",

        "Initial order status incorrect."

    )


run_test(

    "48 - Initial order status",

    verify_placed

)


def simulate_status(expected):

    response = api(

        "POST",

        f"/api/orders/{order_id}/simulate",

        user=main_user

    )

    check_status(response, 200)

    check(

        response.json()["status"] == expected,

        f"Expected {expected}, got {response.json()['status']}."

    )


run_test(

    "49 - Order ACCEPTED",

    lambda: simulate_status("ACCEPTED")

)


run_test(

    "50 - Order PREPARING",

    lambda: simulate_status("PREPARING")

)


run_test(

    "51 - Order OUT_FOR_DELIVERY",

    lambda: simulate_status("OUT_FOR_DELIVERY")

)


run_test(

    "52 - Order DELIVERED",

    lambda: simulate_status("DELIVERED")

)


run_test(

    "53 - Final tracking verification",

    lambda: check(

        api(

            "GET",

            f"/api/orders/{main_user['user_id']}/{order_id}",

            user=main_user

        ).json()["status"] == "DELIVERED",

        "Final tracking status incorrect."

    )

)


# ==================================================
# TEST 54-59: ORDER CANCELLATION
# ==================================================

cancel_preview = None

cancel_order_id = None


def add_cancel_item():

    response = add_dish(

        cancel_user,

        safe_dish["id"],

        1

    )

    check_status(response, 200)


run_test(

    "54 - Prepare cancellation order",

    add_cancel_item

)


def preview_cancel():

    global cancel_preview

    cancel_preview = api(

        "POST",

        "/api/orders/preview",

        user=cancel_user,

        body={

            "user_id": cancel_user["user_id"]

        }

    )

    check_status(cancel_preview, 200)


run_test(

    "55 - Cancellation order preview",

    preview_cancel

)


def place_cancel():

    global cancel_order_id

    response = api(

        "POST",

        "/api/orders/place",

        user=cancel_user,

        body={

            "user_id": cancel_user["user_id"],

            "confirmation_id": cancel_preview.json()["confirmation_id"]

        }

    )

    check_status(response, 200)

    cancel_order_id = response.json()["order_id"]


run_test(

    "56 - Place cancellation test order",

    place_cancel

)


def cancel_order():

    response = api(

        "POST",

        "/api/orders/cancel",

        user=cancel_user,

        body={

            "user_id": cancel_user["user_id"],

            "order_id": cancel_order_id

        }

    )

    check_status(response, 200)


run_test(

    "57 - Cancel order",

    cancel_order

)


def verify_cancelled():

    response = api(

        "GET",

        f"/api/orders/{cancel_user['user_id']}/{cancel_order_id}",

        user=cancel_user

    )

    check_status(response, 200)

    check(

        response.json()["status"] == "CANCELLED",

        "Order cancellation status incorrect."

    )


run_test(

    "58 - Cancellation status verification",

    verify_cancelled

)


run_test(

    "59 - Cross-user order access denied",

    lambda: check_status(

        api(

            "GET",

            f"/api/orders/{main_user['user_id']}/{order_id}",

            user=other_user

        ),

        403

    )

)


# ==================================================
# GENERATE EVALUATION REPORT
# ==================================================

passed = sum(

    1 for item in results

    if item["status"] == "PASS"

)

failed = sum(

    1 for item in results

    if item["status"] == "FAIL"

)

total = len(results)


report = {

    "project": "Twiggy Genie",

    "total_tests": total,

    "passed": passed,

    "failed": failed,

    "success_rate": round(

        (passed / total) * 100,

        2

    ) if total else 0,

    "results": results

}


with open(

    REPORT_FILE,

    "w",

    encoding="utf-8"

) as file:

    json.dump(

        report,

        file,

        indent=4

    )


# ==================================================
# FINAL SUMMARY
# ==================================================

print("\n")

print("=" * 55)

print("          TWIGGY GENIE EVALUATION REPORT")

print("=" * 55)

print(f"Total Tests : {total}")

print(f"Passed      : {passed}")

print(f"Failed      : {failed}")

print(f"Success Rate: {report['success_rate']}%")

print("=" * 55)

print(f"\nReport saved to: {REPORT_FILE}")

if failed:

    sys.exit(1)

print("\nALL EVALUATION TESTS PASSED!")