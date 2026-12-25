import uuid
import math
from threading import Lock

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app.api.data import dishes_by_id, restaurants_by_id
from app.api import auth


# =====================================================
# DELIVERY DISTANCE AND ETA
# =====================================================

def calculate_distance_km(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


def calculate_delivery_eta(dish, restaurant, user):

    prep_minutes = dish["prep_minutes"]

    # USE DELIVERY DESTINATION COORDINATES
    delivery_latitude = user.get("delivery_latitude")
    delivery_longitude = user.get("delivery_longitude")

    if (
        delivery_latitude is None
        or delivery_longitude is None
    ):

        return {
            "prep_minutes": prep_minutes,
            "travel_minutes": None,
            "total_eta_minutes": None,
            "message": (
                "Delivery coordinates are required "
                "for ETA calculation."
            )
        }

    distance = calculate_distance_km(
        restaurant["lat"],
        restaurant["lng"],
        delivery_latitude,
        delivery_longitude
    )

    average_speed_kmh = 20

    travel_minutes = math.ceil(
        (distance / average_speed_kmh) * 60
    )

    total_eta = prep_minutes + travel_minutes

    return {
        "distance_km": round(distance, 2),
        "prep_minutes": prep_minutes,
        "travel_minutes": travel_minutes,
        "total_eta_minutes": total_eta
    }


# =====================================================
# TEMPORARY IN-MEMORY STORAGE
# =====================================================

carts = {}
orders = {}
confirmations = {}


# =====================================================
# ADD DISH TO CART
# =====================================================

def add_to_cart(
    user_id: str,
    dish_id: str,
    quantity: int = 1
):

    if dish_id not in dishes_by_id:

        raise HTTPException(
            404,
            "Dish not found"
        )

    if quantity < 1:

        raise HTTPException(
            400,
            "Quantity must be at least 1"
        )

    user = auth.get_user_by_id(user_id)

    if not user:

        raise HTTPException(
            404,
            "User not found"
        )

    dish = dishes_by_id[dish_id]

    restaurant = restaurants_by_id[dish["restaurant_id"]]

    # RESTAURANT AVAILABILITY

    if not restaurant["is_open"]:

        raise HTTPException(
            400,
            "Restaurant is closed"
        )

    # DIET GUARDRAILS

    diet = user["diet"]

    veg_type = dish["veg_type"]

    if diet == "veg" and veg_type != "veg":

        raise HTTPException(
            400,
            "This dish does not match your vegetarian preference"
        )

    if diet == "jain" and (
        veg_type != "veg"
        or not dish["jain_friendly"]
    ):

        raise HTTPException(
            400,
            "This dish is not suitable for Jain preference"
        )

    if diet == "eggetarian" and veg_type in {"nonveg", "non_veg"}:

        raise HTTPException(
            400,
            "This dish does not match your eggetarian preference"
        )

    # ALLERGEN GUARDRAILS

    user_allergens = {
        a.lower()
        for a in user.get("allergens", [])
    }

    dish_allergens = {
        a.lower()
        for a in dish.get("allergens", [])
    }

    blocked = user_allergens.intersection(dish_allergens)

    if blocked:

        raise HTTPException(
            400,
            "Dish contains your restricted allergen(s): "
            + ", ".join(sorted(blocked))
        )

    # CART MANAGEMENT

    cart = carts.setdefault(
        user_id,
        {"items": []}
    )

    if cart["items"]:

        existing_restaurant = (
            cart["items"][0]["restaurant_id"]
        )

        if existing_restaurant != dish["restaurant_id"]:

            raise HTTPException(
                400,
                "One restaurant per cart. "
                "Clear the cart before changing restaurants."
            )

    current_total = sum(
        item["price"] * item["quantity"]
        for item in cart["items"]
    )

    new_total = current_total + (
        dish["price"] * quantity
    )

    # BUDGET GUARDRAIL

    if new_total > user["budget"]:

        raise HTTPException(
            400,
            f"Cart exceeds your budget of {user['budget']}"
        )

    # UPDATE EXISTING ITEM OR ADD NEW ITEM

    for item in cart["items"]:

        if item["dish_id"] == dish_id:

            item["quantity"] += quantity

            break

    else:

        cart["items"].append({
            "dish_id": dish_id,
            "restaurant_id": dish["restaurant_id"],
            "name": dish["name"],
            "price": dish["price"],
            "quantity": quantity,
        })

    return view_cart(user_id)


# =====================================================
# VIEW CART
# =====================================================

def view_cart(user_id: str):

    cart = carts.get(
        user_id,
        {"items": []}
    )

    total = sum(
        item["price"] * item["quantity"]
        for item in cart["items"]
    )

    return {
        "user_id": user_id,
        "items": cart["items"],
        "total": total,
    }


# =====================================================
# REMOVE ITEM FROM CART
# =====================================================

def remove_from_cart(
    user_id: str,
    dish_id: str
):

    cart = carts.get(user_id)

    if not cart:

        raise HTTPException(
            404,
            "Cart is empty"
        )

    cart["items"] = [
        item
        for item in cart["items"]
        if item["dish_id"] != dish_id
    ]

    return view_cart(user_id)


# =====================================================
# CLEAR CART
# =====================================================

def clear_cart(user_id: str):

    carts[user_id] = {
        "items": []
    }

    return view_cart(user_id)


# =====================================================
# PREVIEW ORDER
# =====================================================

def preview_order(user_id: str):

    cart = view_cart(user_id)

    if not cart["items"]:

        raise HTTPException(
            400,
            "Cart is empty"
        )

    user = auth.get_user_by_id(user_id)

    if not user:

        raise HTTPException(
            404,
            "User not found"
        )

    restaurant_id = (
        cart["items"][0]["restaurant_id"]
    )

    restaurant = restaurants_by_id.get(restaurant_id)

    if not restaurant:

        raise HTTPException(
            404,
            "Restaurant not found"
        )

    if not restaurant["is_open"]:

        raise HTTPException(
            400,
            "Restaurant is closed"
        )

    # CALCULATE DELIVERY ETA

    items_with_eta = []

    eta_values = []

    for item in cart["items"]:

        dish = dishes_by_id[item["dish_id"]]

        eta = calculate_delivery_eta(
            dish,
            restaurant,
            user
        )

        updated_item = {
            **item,
            "delivery_eta": eta
        }

        items_with_eta.append(updated_item)

        if eta["total_eta_minutes"] is not None:

            eta_values.append(
                eta["total_eta_minutes"]
            )

    total_eta = (
        max(eta_values)
        if eta_values
        else None
    )

    # GENERATE CONFIRMATION ID

    confirmation_id = str(uuid.uuid4())

    # SAVE CART SNAPSHOT

    cart_snapshot = {
        "user_id": cart["user_id"],
        "items": [
            item.copy()
            for item in cart["items"]
        ],
        "total": cart["total"]
    }

    confirmations[confirmation_id] = {
        "user_id": user_id,
        "cart": cart_snapshot,
        "expires_at": (
            datetime.now(timezone.utc)
            + timedelta(minutes=10)
        ),
        "used": False,
    }

    return {
        "confirmation_id": confirmation_id,
        "restaurant": restaurant["name"],
        "items": items_with_eta,
        "total": cart["total"],
        "estimated_delivery_minutes": total_eta,
        "message": (
            "Please confirm before placing your order."
        )
    }


# =====================================================
# PLACE ORDER
# =====================================================

def _place_order_unlocked(
    user_id: str,
    confirmation_id: str
):

    # VERIFY CONFIRMATION

    confirmation = confirmations.get(confirmation_id)

    if not confirmation:

        raise HTTPException(
            400,
            "Invalid confirmation ID"
        )

    # VERIFY USER OWNERSHIP

    if confirmation["user_id"] != user_id:

        raise HTTPException(
            403,
            "Confirmation belongs to another user"
        )

    # PREVENT REUSE

    if confirmation["used"]:

        raise HTTPException(
            400,
            "Confirmation already used"
        )

    # VERIFY EXPIRY

    if datetime.now(timezone.utc) > confirmation["expires_at"]:

        raise HTTPException(
            400,
            "Confirmation expired"
        )

    # VERIFY CART HAS NOT CHANGED

    current_cart = view_cart(user_id)

    if current_cart != confirmation["cart"]:

        raise HTTPException(
            400,
            "Cart changed. Preview the order again."
        )

    # RECHECK RESTAURANT AVAILABILITY

    restaurant_id = (
        confirmation["cart"]["items"][0]["restaurant_id"]
    )

    restaurant = restaurants_by_id.get(restaurant_id)

    if not restaurant:

        raise HTTPException(
            404,
            "Restaurant not found"
        )

    if not restaurant["is_open"]:

        confirmation["used"] = True

        raise HTTPException(
            400,
            "Restaurant is closed. "
            "Please try again when it reopens."
        )

    # MARK CONFIRMATION AS USED

    confirmation["used"] = True

    # CREATE ORDER

    order_id = (
        "ORD-"
        + uuid.uuid4().hex[:8].upper()
    )

    order = {
        "order_id": order_id,
        "user_id": user_id,
        "items": confirmation["cart"]["items"],
        "total": confirmation["cart"]["total"],
        "status": "PLACED",
        "created_at": (
            datetime.now(timezone.utc).isoformat()
        ),
    }

    orders[order_id] = order

    # CLEAR CART AFTER SUCCESSFUL ORDER

    clear_cart(user_id)

    return order


_confirmation_lock = Lock()


def place_order(user_id: str, confirmation_id: str):
    with _confirmation_lock:
        return _place_order_unlocked(user_id, confirmation_id)


# =====================================================
# TRACK ORDER
# =====================================================

def track_order(
    user_id: str,
    order_id: str
):

    order = orders.get(order_id)

    if not order or order["user_id"] != user_id:

        raise HTTPException(
            404,
            "Order not found"
        )

    return order


# =====================================================
# CANCEL ORDER
# =====================================================

def cancel_order(
    user_id: str,
    order_id: str
):

    order = orders.get(order_id)

    if not order or order["user_id"] != user_id:

        raise HTTPException(
            404,
            "Order not found"
        )

    if order["status"] not in [
        "PLACED",
        "ACCEPTED"
    ]:

        raise HTTPException(
            400,
            "Order cannot be cancelled now"
        )

    order["status"] = "CANCELLED"

    return order


# =====================================================
# ORDER STATUS SIMULATOR
# =====================================================

ORDER_STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]


def simulate_order_status(order_id: str):

    order = orders.get(order_id)

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    current_status = order["status"]

    if current_status == "CANCELLED":

        raise HTTPException(
            status_code=400,
            detail="Order has been cancelled"
        )

    if current_status not in ORDER_STATUSES:

        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    current_index = ORDER_STATUSES.index(
        current_status
    )

    if current_index < len(ORDER_STATUSES) - 1:

        order["status"] = (
            ORDER_STATUSES[current_index + 1]
        )

    return {
        "order_id": order_id,
        "user_id": order["user_id"],
        "status": order["status"],
        "message": "Order status updated successfully"
    }