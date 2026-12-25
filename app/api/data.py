import json
from pathlib import Path

# Locate the project dataset folder
DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "twiggy_genie_v1"


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# Load all datasets
restaurants = load_json("restaurants.json")
dishes = load_json("dishes.json")
intents = load_json("intents.json")


# Create lookup dictionaries for faster access
restaurants_by_id = {
    restaurant["id"]: restaurant
    for restaurant in restaurants
}

dishes_by_id = {
    dish["id"]: dish
    for dish in dishes
}


def get_restaurant_dishes(restaurant_id):
    return [
        dish
        for dish in dishes
        if dish["restaurant_id"] == restaurant_id
    ]


print(f"Loaded {len(restaurants)} restaurants")
print(f"Loaded {len(dishes)} dishes")
print(f"Loaded {len(intents)} sample intents")