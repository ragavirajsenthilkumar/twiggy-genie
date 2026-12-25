from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from app.api import auth, commerce

from app.api.data import (
    restaurants,
    dishes,
    restaurants_by_id,
    dishes_by_id,
)


# =====================================================
# APPLICATION
# =====================================================

app = FastAPI(
    title="Twiggy Commerce API",
    description="Food ordering API for Twiggy Genie",
    version="1.0.0",
)


# =====================================================
# REQUEST MODELS
# =====================================================

class CartRequest(BaseModel):
    user_id: str
    dish_id: str
    quantity: int = Field(default=1, ge=1)


class UserRequest(BaseModel):
    user_id: str


class OrderRequest(BaseModel):
    user_id: str
    confirmation_id: str


class CancelRequest(BaseModel):
    user_id: str
    order_id: str


class ProfileRequest(BaseModel):
    diet: str
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float = Field(default=500, gt=0)

    # Physical GPS location
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    # Delivery destination
    delivery_latitude: float | None = Field(
        default=None, ge=-90, le=90
    )
    delivery_longitude: float | None = Field(
        default=None, ge=-180, le=180
    )

    address: str = ""


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)
    address: str = Field(min_length=5, max_length=300)

    diet: str
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float = Field(default=500, gt=0)

    # Physical GPS location
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    # Delivery destination
    delivery_latitude: float | None = Field(
        default=None, ge=-90, le=90
    )
    delivery_longitude: float | None = Field(
        default=None, ge=-180, le=180
    )


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    address: str | None = Field(
        default=None,
        min_length=5,
        max_length=300
    )

    diet: str | None = None
    allergens: list[str] | None = None
    city: str | None = None

    budget: float | None = Field(
        default=None,
        gt=0
    )

    # Physical GPS location
    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    # Delivery destination
    delivery_latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    delivery_longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )


# =====================================================
# VALIDATION
# =====================================================

VALID_DIETS = [
    "veg",
    "jain",
    "eggetarian",
    "nonveg",
]


def validate_diet(diet):

    if diet not in VALID_DIETS:

        raise HTTPException(
            status_code=400,
            detail="Invalid diet preference"
        )


def validate_coordinate_pair(latitude, longitude, label):

    if (latitude is None) != (longitude is None):

        raise HTTPException(
            status_code=400,
            detail=f"Both {label} latitude and longitude are required."
        )


# =====================================================
# AUTHENTICATION
# =====================================================

security = HTTPBearer(
    scheme_name="Bearer Token",
    description="Enter your Twiggy Genie authentication token"
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    user = auth.get_user_from_token(token)

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return user


# =====================================================
# HOME AND HEALTH
# =====================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to Twiggy Commerce API"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# =====================================================
# M1 - CUSTOMER REGISTRATION
# =====================================================

@app.post("/api/auth/register")
def register(request: RegisterRequest):

    validate_diet(request.diet)

    validate_coordinate_pair(
        request.latitude,
        request.longitude,
        "GPS"
    )

    validate_coordinate_pair(
        request.delivery_latitude,
        request.delivery_longitude,
        "delivery"
    )

    if not request.email.strip():

        raise HTTPException(
            status_code=400,
            detail="Email is required"
        )

    if not request.password:

        raise HTTPException(
            status_code=400,
            detail="Password is required"
        )

    try:

        return auth.register_user(
            request,
            request.password
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# =====================================================
# M1 - CUSTOMER LOGIN
# =====================================================

@app.post("/api/auth/login")
def login(request: LoginRequest):

    try:

        return auth.login_user(
            request.email,
            request.password
        )

    except ValueError:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )


# =====================================================
# M1 - CUSTOMER LOGOUT
# =====================================================

@app.post("/api/auth/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user=Depends(get_current_user)
):

    revoked = auth.revoke_token(credentials.credentials)

    if not revoked:

        raise HTTPException(
            status_code=401,
            detail="Session could not be revoked"
        )

    return {
        "message": "Successfully logged out"
    }


# =====================================================
# M1 - EVALUATION TOKEN
# =====================================================

@app.post("/api/eval/token")
def generate_token(profile: ProfileRequest):

    validate_diet(profile.diet)

    validate_coordinate_pair(
        profile.latitude,
        profile.longitude,
        "GPS"
    )

    validate_coordinate_pair(
        profile.delivery_latitude,
        profile.delivery_longitude,
        "delivery"
    )

    return auth.create_user(profile)


# =====================================================
# M1 - CURRENT USER PROFILE
# =====================================================

@app.get("/api/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):

    return current_user


# =====================================================
# M1 - UPDATE USER PROFILE
# =====================================================

@app.put("/api/me")
def update_my_profile(
    request: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user)
):

    updates = request.model_dump(exclude_unset=True)

    if updates.get("diet") is not None:

        validate_diet(updates["diet"])

    user_id = current_user["user_id"]

    user = auth.get_user_by_id(user_id)

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    validate_coordinate_pair(
        updates.get("latitude"),
        updates.get("longitude"),
        "GPS"
    )

    validate_coordinate_pair(
        updates.get("delivery_latitude"),
        updates.get("delivery_longitude"),
        "delivery"
    )

    updates = {
        key: value
        for key, value in updates.items()
        if value is not None
    }

    updated_user = auth.update_user_profile(
        user_id,
        updates
    )

    return auth.get_public_profile(updated_user)


# =====================================================
# M2 - RESTAURANT SEARCH
# =====================================================

@app.get("/api/restaurants")
def search_restaurants(

    city: str | None = None,

    cuisine: str | None = None,

    min_rating: float = 0,

    min_price: float | None = None,

    max_price: float | None = None,

    veg_only: bool = False,

    open_only: bool = True,

    # Physical GPS coordinates
    latitude: float | None = None,

    longitude: float | None = None,

    # Delivery destination coordinates
    delivery_latitude: float | None = None,

    delivery_longitude: float | None = None,

    max_distance_km: float | None = None,

    max_eta_minutes: int | None = None,

):

    results = restaurants

    # -------------------------------------------------
    # CITY FILTER
    # -------------------------------------------------

    if city:

        results = [
            r for r in results
            if r["city"].lower() == city.lower()
        ]

    # -------------------------------------------------
    # CUISINE FILTER
    # -------------------------------------------------

    if cuisine:

        results = [
            r for r in results
            if cuisine.lower() in r["cuisine"].lower()
        ]

    # -------------------------------------------------
    # RATING FILTER
    # -------------------------------------------------

    if min_rating:

        results = [
            r for r in results
            if r["rating"] >= min_rating
        ]

    # -------------------------------------------------
    # OPEN RESTAURANT FILTER
    # -------------------------------------------------

    if open_only:

        results = [
            r for r in results
            if r["is_open"]
        ]

    # -------------------------------------------------
    # VEGETARIAN FILTER
    # -------------------------------------------------

    if veg_only:

        results = [
            r for r in results
            if any(
                d["veg_type"] == "veg"
                for d in dishes
                if d["restaurant_id"] == r["id"]
            )
        ]

    # -------------------------------------------------
    # PRICE FILTER
    # Uses restaurant price_band
    # -------------------------------------------------

    if min_price is not None or max_price is not None:

        results = [
            restaurant
            for restaurant in results
            if (
                min_price is None
                or restaurant["price_band"] >= min_price
            )
            and (
                max_price is None
                or restaurant["price_band"] <= max_price
            )
        ]

    # -------------------------------------------------
    # LOCATION VALIDATION
    # -------------------------------------------------

    validate_coordinate_pair(
        latitude,
        longitude,
        "GPS"
    )

    validate_coordinate_pair(
        delivery_latitude,
        delivery_longitude,
        "delivery"
    )

    # Delivery coordinates take priority for
    # delivery distance and ETA calculations.
    #
    # Legacy latitude/longitude requests continue
    # to work when delivery coordinates are absent.

    effective_latitude = (
        delivery_latitude
        if delivery_latitude is not None
        else latitude
    )

    effective_longitude = (
        delivery_longitude
        if delivery_longitude is not None
        else longitude
    )

    # -------------------------------------------------
    # DISTANCE VALIDATION
    # -------------------------------------------------

    if max_distance_km is not None:

        if max_distance_km < 0:

            raise HTTPException(
                status_code=400,
                detail="Maximum distance cannot be negative."
            )

    # -------------------------------------------------
    # ETA VALIDATION
    # -------------------------------------------------

    if max_eta_minutes is not None:

        if max_eta_minutes < 0:

            raise HTTPException(
                status_code=400,
                detail="Maximum ETA cannot be negative."
            )

    if (
        max_distance_km is not None
        or max_eta_minutes is not None
    ) and effective_latitude is None:

        raise HTTPException(
            status_code=400,
            detail=(
                "Customer delivery coordinates are required "
                "for distance and ETA filtering."
            )
        )

    # -------------------------------------------------
    # DISTANCE AND ETA CALCULATION
    # -------------------------------------------------

    if (
        effective_latitude is not None
        and effective_longitude is not None
    ):

        customer_location = {
            "delivery_latitude": effective_latitude,
            "delivery_longitude": effective_longitude
        }

        located_results = []

        for restaurant in results:

            distance = commerce.calculate_distance_km(
                effective_latitude,
                effective_longitude,
                restaurant["lat"],
                restaurant["lng"]
            )

            restaurant_dishes = [
                d for d in dishes
                if d["restaurant_id"] == restaurant["id"]
            ]

            eta_options = []

            for dish in restaurant_dishes:

                eta = commerce.calculate_delivery_eta(
                    dish,
                    restaurant,
                    customer_location
                )

                if eta["total_eta_minutes"] is not None:

                    eta_options.append(eta)

            fastest_eta = (

                min(
                    eta_options,
                    key=lambda item: item["total_eta_minutes"]
                )

                if eta_options

                else None
            )

            # Apply maximum distance filter.

            if (
                max_distance_km is not None
                and distance > max_distance_km
            ):

                continue

            # Apply maximum ETA filter.

            if max_eta_minutes is not None:

                if fastest_eta is None:
                    continue

                if (
                    fastest_eta["total_eta_minutes"]
                    > max_eta_minutes
                ):

                    continue

            restaurant_result = {
                **restaurant,
                "distance_km": round(distance, 2),
                "delivery_estimate": fastest_eta
            }

            located_results.append(restaurant_result)

        results = located_results

    # -------------------------------------------------
    # RESPONSE
    # -------------------------------------------------

    return {
        "count": len(results),
        "restaurants": results
    }


# =====================================================
# M2 - MENU AND DISHES
# =====================================================

@app.get("/api/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: str):

    restaurant = restaurants_by_id.get(restaurant_id)

    if not restaurant:

        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    menu = [
        dish for dish in dishes
        if dish["restaurant_id"] == restaurant_id
    ]

    return {
        "restaurant": restaurant,
        "count": len(menu),
        "menu": menu
    }


@app.get("/api/dishes/{dish_id}")
def get_dish(dish_id: str):

    dish = dishes_by_id.get(dish_id)

    if not dish:

        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    return dish


# =====================================================
# CART ENDPOINTS
# AUTHENTICATED
# =====================================================

@app.post("/api/cart/add")
def add_cart_item(
    request: CartRequest,
    current_user: dict = Depends(get_current_user)
):

    if request.user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's cart"
        )

    return commerce.add_to_cart(
        request.user_id,
        request.dish_id,
        request.quantity
    )


@app.get("/api/cart/{user_id}")
def get_cart(
    user_id: str,
    current_user: dict = Depends(get_current_user)
):

    if user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's cart"
        )

    return commerce.view_cart(user_id)


@app.delete("/api/cart/{user_id}/remove/{dish_id}")
def remove_cart_item(
    user_id: str,
    dish_id: str,
    current_user: dict = Depends(get_current_user)
):

    if user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's cart"
        )

    return commerce.remove_from_cart(
        user_id,
        dish_id
    )


@app.delete("/api/cart/{user_id}/clear")
def empty_cart(
    user_id: str,
    current_user: dict = Depends(get_current_user)
):

    if user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's cart"
        )

    return commerce.clear_cart(user_id)


# =====================================================
# ORDER PREVIEW
# =====================================================

@app.post("/api/orders/preview")
def order_preview(
    request: UserRequest,
    current_user: dict = Depends(get_current_user)
):

    if request.user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's orders"
        )

    return commerce.preview_order(request.user_id)


# =====================================================
# PLACE ORDER
# =====================================================

@app.post("/api/orders/place")
def order_place(
    request: OrderRequest,
    current_user: dict = Depends(get_current_user)
):

    if request.user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's orders"
        )

    return commerce.place_order(
        request.user_id,
        request.confirmation_id
    )


# =====================================================
# TRACK ORDER
# =====================================================

@app.get("/api/orders/{user_id}/{order_id}")
def order_track(
    user_id: str,
    order_id: str,
    current_user: dict = Depends(get_current_user)
):

    if user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's orders"
        )

    return commerce.track_order(
        user_id,
        order_id
    )


# =====================================================
# CANCEL ORDER
# =====================================================

@app.post("/api/orders/cancel")
def order_cancel(
    request: CancelRequest,
    current_user: dict = Depends(get_current_user)
):

    if request.user_id != current_user["user_id"]:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's orders"
        )

    return commerce.cancel_order(
        request.user_id,
        request.order_id
    )


# =====================================================
# ORDER STATUS SIMULATOR
# =====================================================

@app.post("/api/orders/{order_id}/simulate")
def simulate_order(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):

    order = commerce.orders.get(order_id)

    if (
        not order
        or order["user_id"] != current_user["user_id"]
    ):

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return commerce.simulate_order_status(order_id)
