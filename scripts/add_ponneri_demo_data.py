import json
from pathlib import Path
from collections import Counter

# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "twiggy_genie_v1"

RESTAURANTS_FILE = DATA_DIR / "restaurants.json"
DISHES_FILE = DATA_DIR / "dishes.json"

# =====================================================
# PONNERI DEMO RESTAURANTS
# Coordinates are demo location references.
# Menus and operating hours are sample data.
# =====================================================

new_restaurants = [
    {
        "id": "R121",
        "name": "SS Hyderabad Biryani",
        "city": "Ponneri",
        "cuisine": "Biryani",
        "description": "Demo listing for Twiggy Genie testing. Sample menu, not a verified live offering.",
        "address": "Tiruvottiyur High Road, NGO Nagar Extension, Ponneri, Tamil Nadu 601204",
        "lat": 13.33267,
        "lng": 80.19429,
        "rating": 4.6,
        "open_hours": "10:00-23:00",
        "is_open": True,
        "price_band": 2
    },
    {
        "id": "R122",
        "name": "Sri Saravanaa Bavan",
        "city": "Ponneri",
        "cuisine": "South Indian",
        "description": "Demo listing for Twiggy Genie testing. Sample menu, not a verified live offering.",
        "address": "New Car Street, near Ponneri New Bus Stand, Ponneri, Tamil Nadu 601204",
        "lat": 13.33585,
        "lng": 80.19391,
        "rating": 4.0,
        "open_hours": "07:00-22:00",
        "is_open": True,
        "price_band": 1
    },
    {
        "id": "R123",
        "name": "The Express Dhaba",
        "city": "Ponneri",
        "cuisine": "North Indian",
        "description": "Demo listing for Twiggy Genie testing. Sample menu, not a verified live offering.",
        "address": "Samundeeswari Nagar, Thadaperumbakkam, Ponneri, Tamil Nadu 601204",
        "lat": 13.31905,
        "lng": 80.20374,
        "rating": 4.1,
        "open_hours": "11:00-23:00",
        "is_open": True,
        "price_band": 2
    },
    {
        "id": "R124",
        "name": "New Sri Balaji Cafe",
        "city": "Ponneri",
        "cuisine": "South Indian",
        "description": "Demo listing for Twiggy Genie testing. Sample menu, not a verified live offering.",
        "address": "Theradi Street, NGO Nagar Extension, Ponneri, Tamil Nadu 601204",
        "lat": 13.33647,
        "lng": 80.19372,
        "rating": 3.8,
        "open_hours": "07:00-22:00",
        "is_open": True,
        "price_band": 1
    },
    {
        "id": "R125",
        "name": "Sri Balaji Cafe Restaurant",
        "city": "Ponneri",
        "cuisine": "Multi Cuisine",
        "description": "Demo listing for Twiggy Genie testing. Sample menu, not a verified live offering.",
        "address": "NGO Nagar Extension, Ponneri, Tamil Nadu 601204",
        "lat": 13.33525,
        "lng": 80.19065,
        "rating": 3.9,
        "open_hours": "08:00-22:00",
        "is_open": True,
        "price_band": 2
    }
]

# =====================================================
# SAMPLE MENUS - 25 DISHES PER RESTAURANT
# =====================================================

menus = {
    "R121": [
        "Chicken Biryani", "Mutton Biryani", "Egg Biryani",
        "Veg Biryani", "Chicken 65", "Chicken Fried Rice",
        "Chicken Noodles", "Egg Fried Rice", "Pepper Chicken",
        "Chicken Tikka", "Tandoori Chicken", "Butter Chicken",
        "Chicken Kebab", "Mutton Curry", "Chicken Curry",
        "Paneer Biryani", "Jeera Rice", "Curd Rice",
        "Chilli Chicken", "Garlic Chicken", "Chicken Lollipop",
        "Plain Rice", "Onion Raita", "Gulab Jamun", "Bread Halwa"
    ],
    "R122": [
        "Idli", "Medu Vada", "Masala Dosa", "Plain Dosa",
        "Ghee Roast Dosa", "Pongal", "Poori Masala",
        "Onion Uttapam", "Rava Dosa", "Paper Roast",
        "Sambar Rice", "Curd Rice", "Lemon Rice",
        "Tomato Rice", "Vegetable Meals", "Mini Meals",
        "Chapati Kurma", "Parotta", "Paneer Dosa",
        "Mysore Masala Dosa", "Upma", "Kesari",
        "Filter Coffee", "Badam Milk", "Payasam"
    ],
    "R123": [
        "Butter Chicken", "Chicken Curry", "Mutton Curry",
        "Paneer Butter Masala", "Dal Fry", "Dal Tadka",
        "Jeera Rice", "Vegetable Pulao", "Chicken Pulao",
        "Chicken Fried Rice", "Egg Fried Rice", "Veg Fried Rice",
        "Butter Naan", "Garlic Naan", "Plain Naan",
        "Tandoori Roti", "Chapati", "Chicken Tikka",
        "Paneer Tikka", "Chicken Kebab", "Chilli Chicken",
        "Aloo Paratha", "Gobi Manchurian", "Gulab Jamun",
        "Lassi"
    ],
    "R124": [
        "Idli", "Sambar Idli", "Medu Vada", "Masala Dosa",
        "Plain Dosa", "Onion Dosa", "Ghee Roast",
        "Pongal", "Poori Masala", "Rava Dosa",
        "Uttapam", "Onion Uttapam", "Upma",
        "Lemon Rice", "Tomato Rice", "Curd Rice",
        "Sambar Rice", "Vegetable Meals", "Chapati",
        "Parotta", "Vegetable Kurma", "Paneer Dosa",
        "Kesari", "Filter Coffee", "Tea"
    ],
    "R125": [
        "Chicken Fried Rice", "Veg Fried Rice", "Egg Fried Rice",
        "Chicken Noodles", "Veg Noodles", "Egg Noodles",
        "Gobi Manchurian", "Chilli Chicken", "Paneer Manchurian",
        "Chicken 65", "Paneer Butter Masala", "Butter Naan",
        "Garlic Naan", "Chicken Biryani", "Veg Biryani",
        "Egg Biryani", "Mushroom Fried Rice", "Mushroom Noodles",
        "Schezwan Fried Rice", "Schezwan Noodles",
        "Tandoori Roti", "Dal Fry", "Jeera Rice",
        "Gulab Jamun", "Ice Cream"
    ]
}

# =====================================================
# LOAD EXISTING DATA
# =====================================================

with open(RESTAURANTS_FILE, "r", encoding="utf-8") as f:
    restaurants = json.load(f)

with open(DISHES_FILE, "r", encoding="utf-8") as f:
    dishes = json.load(f)

# =====================================================
# SAFETY CHECKS - STOP IF DATA IS UNEXPECTED
# =====================================================

if len(restaurants) != 120:
    raise ValueError(
        f"Expected 120 existing restaurants, found {len(restaurants)}"
    )

if len(dishes) != 3000:
    raise ValueError(
        f"Expected 3000 existing dishes, found {len(dishes)}"
    )

restaurant_ids = {r["id"] for r in restaurants}
dish_ids = {d["id"] for d in dishes}

for restaurant in new_restaurants:
    if restaurant["id"] in restaurant_ids:
        raise ValueError(f"Duplicate restaurant ID: {restaurant['id']}")

if len(new_restaurants) != 5:
    raise ValueError("Expected exactly 5 new restaurants.")

for restaurant_id, menu in menus.items():
    if len(menu) != 25:
        raise ValueError(f"{restaurant_id} must have exactly 25 dishes.")

# =====================================================
# GENERATE 125 NEW DISHES
# =====================================================

new_dishes = []

next_dish_number = 3001

for restaurant_id, menu in menus.items():

    for dish_name in menu:

        dish_id = f"D{next_dish_number:04d}"

        if dish_id in dish_ids:
            raise ValueError(f"Duplicate dish ID: {dish_id}")

        is_veg = not any(
            word in dish_name.lower()
            for word in [
                "chicken", "mutton", "egg"
            ]
        )

        new_dishes.append({
            "id": dish_id,
            "restaurant_id": restaurant_id,
            "name": dish_name,
            "veg_type": "veg" if is_veg else "non_veg",
            "jain_friendly": False,
            "spice_level": 2,
            "allergens": [],
            "price": 100 + (next_dish_number % 250),
            "prep_minutes": 15,
            "rating": 4.0
        })

        next_dish_number += 1

# =====================================================
# FINAL VALIDATION BEFORE SAVING
# =====================================================

all_restaurants = restaurants + new_restaurants
all_dishes = dishes + new_dishes

if len(all_restaurants) != 125:
    raise ValueError("Final restaurant count is incorrect.")

if len(all_dishes) != 3125:
    raise ValueError("Final dish count is incorrect.")

if len({r["id"] for r in all_restaurants}) != 125:
    raise ValueError("Restaurant IDs are not unique.")

if len({d["id"] for d in all_dishes}) != 3125:
    raise ValueError("Dish IDs are not unique.")

valid_restaurant_ids = {r["id"] for r in all_restaurants}

for dish in all_dishes:
    if dish["restaurant_id"] not in valid_restaurant_ids:
        raise ValueError(f"Invalid restaurant reference: {dish['id']}")

counts = Counter(d["restaurant_id"] for d in all_dishes)

for restaurant in all_restaurants:
    if counts[restaurant["id"]] != 25:
        raise ValueError(
            f"{restaurant['id']} has an incorrect dish count."
        )

# =====================================================
# WRITE BOTH FILES SAFELY
# =====================================================

restaurant_temp = RESTAURANTS_FILE.with_suffix(".json.tmp")
dish_temp = DISHES_FILE.with_suffix(".json.tmp")

try:
    restaurant_temp.write_text(
        json.dumps(all_restaurants, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    dish_temp.write_text(
        json.dumps(all_dishes, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    # Verify temporary files before replacing originals.
    json.loads(restaurant_temp.read_text(encoding="utf-8"))
    json.loads(dish_temp.read_text(encoding="utf-8"))

    restaurant_temp.replace(RESTAURANTS_FILE)
    dish_temp.replace(DISHES_FILE)

except Exception:
    if restaurant_temp.exists():
        restaurant_temp.unlink()

    if dish_temp.exists():
        dish_temp.unlink()

    raise

# =====================================================
# SUCCESS REPORT
# =====================================================

print("\n===================================")
print("PONNERI DATA UPDATE SUCCESSFUL")
print("===================================")
print("Total restaurants:", len(all_restaurants))
print("Total dishes:", len(all_dishes))
print("New restaurants: 5")
print("New dishes: 125")
print("\nNew restaurant IDs:")

for restaurant in new_restaurants:
    print(restaurant["id"], "-", restaurant["name"])

print("\nDish counts for new restaurants:")

for restaurant_id in menus:
    print(restaurant_id, "-", counts[restaurant_id], "dishes")

print("\nBoth JSON files saved successfully.")
print("===================================")