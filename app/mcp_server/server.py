import os
import httpx

from dotenv import load_dotenv
from mcp.server import MCPServer
from mcp.server.mcpserver import Context


# =====================================================
# CONFIGURATION
# =====================================================

load_dotenv()

API_URL = os.getenv(
    "BACKEND_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


mcp = MCPServer(
    name="Twiggy Genie MCP Server",
    instructions="Food ordering tools for Twiggy Genie."
)


# =====================================================
# AUTHENTICATION
# =====================================================

async def get_user(ctx: Context):

    headers = ctx.headers or {}

    authorization = headers.get("authorization")

    if (
        not authorization
        or not authorization.lower().startswith("bearer ")
    ):

        raise ValueError("Bearer token is required")

    async with httpx.AsyncClient() as client:

        response = await client.get(
            f"{API_URL}/api/me",
            headers={
                "Authorization": authorization
            },
            timeout=15
        )

    if response.status_code != 200:

        raise ValueError("Invalid or expired bearer token")

    return response.json()


# =====================================================
# API REQUEST HELPER
# =====================================================

async def api_request(
    method,
    path,
    ctx,
    params=None,
    body=None
):

    headers = ctx.headers or {}

    authorization = headers.get("authorization")

    if (
        not authorization
        or not authorization.lower().startswith("bearer ")
    ):

        raise ValueError("Bearer token is required")

    async with httpx.AsyncClient() as client:

        response = await client.request(
            method=method,
            url=f"{API_URL}{path}",
            headers={
                "Authorization": authorization
            },
            params=params,
            json=body,
            timeout=20
        )

    if response.status_code >= 400:

        try:

            detail = response.json().get(
                "detail",
                response.text
            )

        except Exception:

            detail = response.text

        raise ValueError(str(detail))

    return response.json()


# =====================================================
# TOOL 1: SEARCH RESTAURANTS
# =====================================================

@mcp.tool()
async def search_restaurants(
    ctx: Context,
    city: str = "",
    cuisine: str = "",
    min_rating: float = 0,
    veg_only: bool = False,
    open_only: bool = True,
    min_price: float = 0,
    max_price: float = 10000,
    max_distance_km: float | None = None,
    max_eta_minutes: int | None = None
):
    """
    Search restaurants using city, cuisine, rating,
    vegetarian, price, distance and delivery ETA filters.

    Uses the authenticated customer's saved location
    for distance and ETA calculations.
    """

    user = await get_user(ctx)

    # CUSTOMER LOCATION

    latitude = user.get("latitude")
    longitude = user.get("longitude")

    # VALIDATE CUSTOMER COORDINATES

    if (latitude is None) != (longitude is None):

        raise ValueError(
            "Both customer latitude and longitude "
            "must be configured."
        )

    # DISTANCE AND ETA REQUIRE LOCATION

    if (
        max_distance_km is not None
        or max_eta_minutes is not None
    ) and latitude is None:

        raise ValueError(
            "Please add your delivery coordinates "
            "to your profile before using distance "
            "or ETA filters."
        )

    # CITY

    search_city = city or user.get("city", "")

    # SEARCH PARAMETERS

    params = {
        "city": search_city,
        "cuisine": cuisine,
        "min_rating": min_rating,
        "veg_only": veg_only,
        "open_only": open_only,
        "min_price": min_price,
        "max_price": max_price
    }

    # CUSTOMER COORDINATES

    if latitude is not None and longitude is not None:

        params["latitude"] = latitude
        params["longitude"] = longitude

    # MAXIMUM DISTANCE

    if max_distance_km is not None:

        params["max_distance_km"] = max_distance_km

    # MAXIMUM DELIVERY ETA

    if max_eta_minutes is not None:

        params["max_eta_minutes"] = max_eta_minutes

    # CALL COMMERCE API

    return await api_request(
        "GET",
        "/api/restaurants",
        ctx,
        params=params
    )


# =====================================================
# TOOL 2: GET MENU
# =====================================================

@mcp.tool()
async def get_menu(
    ctx: Context,
    restaurant_id: str
):
    """Get the menu of a restaurant using its restaurant ID."""

    await get_user(ctx)

    return await api_request(
        "GET",
        f"/api/restaurants/{restaurant_id}/menu",
        ctx
    )


# =====================================================
# TOOL 3: ADD TO CART
# =====================================================

@mcp.tool()
async def add_to_cart(
    ctx: Context,
    dish_id: str,
    quantity: int = 1
):
    """Add a dish to the authenticated user's cart."""

    user = await get_user(ctx)

    body = {
        "user_id": user["user_id"],
        "dish_id": dish_id,
        "quantity": quantity
    }

    try:

        return await api_request(
            "POST",
            "/api/cart/add",
            ctx,
            body=body
        )

    except ValueError as error:

        return {
            "success": False,
            "error": str(error)
        }


# =====================================================
# TOOL 4: VIEW CART
# =====================================================

@mcp.tool()
async def view_cart(ctx: Context):
    """View the authenticated user's shopping cart."""

    user = await get_user(ctx)

    return await api_request(
        "GET",
        f"/api/cart/{user['user_id']}",
        ctx
    )


# =====================================================
# TOOL 5: PREVIEW ORDER
# =====================================================

@mcp.tool()
async def preview_order(ctx: Context):
    """Preview the cart and generate an order confirmation ID."""

    user = await get_user(ctx)

    body = {
        "user_id": user["user_id"]
    }

    return await api_request(
        "POST",
        "/api/orders/preview",
        ctx,
        body=body
    )


# =====================================================
# TOOL 6: PLACE ORDER
# =====================================================

@mcp.tool()
async def place_order(
    ctx: Context,
    confirmation_id: str
):
    """
    Place an order using a valid confirmation ID
    generated by preview_order.
    """

    user = await get_user(ctx)

    body = {
        "user_id": user["user_id"],
        "confirmation_id": confirmation_id
    }

    return await api_request(
        "POST",
        "/api/orders/place",
        ctx,
        body=body
    )


# =====================================================
# TOOL 7: TRACK ORDER
# =====================================================

@mcp.tool()
async def track_order(
    ctx: Context,
    order_id: str
):
    """Track the authenticated user's order."""

    user = await get_user(ctx)

    return await api_request(
        "GET",
        f"/api/orders/{user['user_id']}/{order_id}",
        ctx
    )


# =====================================================
# TOOL 8: CANCEL ORDER
# =====================================================

@mcp.tool()
async def cancel_order(
    ctx: Context,
    order_id: str
):
    """Cancel an eligible order belonging to the authenticated user."""

    user = await get_user(ctx)

    body = {
        "user_id": user["user_id"],
        "order_id": order_id
    }

    return await api_request(
        "POST",
        "/api/orders/cancel",
        ctx,
        body=body
    )


# =====================================================
# START MCP SERVER
# =====================================================

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8003")),
        streamable_http_path="/mcp"
    )