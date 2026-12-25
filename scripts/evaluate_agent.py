
import json
import re
import sys
import time
import os
import traceback
import requests

from pathlib import Path

# Make the project root importable.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.agent.gemini_agent import chat_with_gemini


# ==================================================
# CONFIGURATION
# ==================================================

API_URL = "http://127.0.0.1:8000"

DISHES_FILE = (
    ROOT / "data" / "twiggy_genie_v1" / "dishes.json"
)

REPORT_FILE = (
    ROOT / "scripts" / "agent_evaluation_report.json"
)

TIMEOUT = 30

results = []
histories = {}

agent_metrics = []

guardrail_tests = [
    "15 - Budget restriction",
    "16 - Vegetarian restriction",
    "17 - Peanut allergy restriction"
]

# Optional Gemini pricing configuration.
# Set these environment variables using the current
# Gemini API pricing if you want monetary estimates.

INPUT_PRICE = os.getenv(
    "GEMINI_INPUT_USD_PER_1M_TOKENS"
)

OUTPUT_PRICE = os.getenv(
    "GEMINI_OUTPUT_USD_PER_1M_TOKENS"
)


# ==================================================
# BASIC HELPERS
# ==================================================

def check(condition, message):

    if not condition:
        raise AssertionError(message)


def record(name, function):

    try:

        function()

        print(f"[PASS] {name}")

        results.append({
            "test": name,
            "status": "PASS"
        })

    except Exception as error:

        print(f"\n[FAIL] {name}: {error}")

        traceback.print_exception(error)

        results.append({
            "test": name,
            "status": "FAIL",
            "error": str(error),
            "error_type": type(error).__name__
        })


def api_request(
    method,
    path,
    user=None,
    body=None,
    params=None
):

    headers = {}

    if user:
        headers["Authorization"] = (
            f"Bearer {user['token']}"
        )

    return requests.request(
        method,
        API_URL + path,
        headers=headers,
        json=body,
        params=params,
        timeout=TIMEOUT
    )


# ==================================================
# TOKEN USAGE EXTRACTION
# ==================================================

def extract_usage(result):

    """
    Extract token usage if the agent exposes it.

    Different integrations may use different field names.
    """

    usage = result.get("usageMetadata")

    if not usage:
        usage = result.get("usage_metadata")

    if not usage:
        usage = result.get("usage")

    if not isinstance(usage, dict):
        return None

    input_tokens = (
        usage.get("promptTokenCount")
        or usage.get("prompt_tokens")
        or usage.get("input_tokens")
        or 0
    )

    output_tokens = (
        usage.get("candidatesTokenCount")
        or usage.get("completion_tokens")
        or usage.get("output_tokens")
        or 0
    )

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }


# ==================================================
# CREATE TEST USERS
# ==================================================

def create_user(
    city="Hyderabad",
    diet="veg",
    allergens=None,
    budget=10000
):

    response = api_request(
        "POST",
        "/api/eval/token",
        body={
            "diet": diet,
            "allergens": allergens or [],
            "city": city,
            "budget": budget
        }
    )

    check(
        response.status_code == 200,
        f"User creation failed: {response.text}"
    )

    data = response.json()

    return {
        "token": data["token"],
        "user_id": data["profile"]["user_id"]
    }


# ==================================================
# LOAD DATASET
# ==================================================

with open(
    DISHES_FILE,
    "r",
    encoding="utf-8"
) as file:

    dishes = json.load(file)


restaurant_response = api_request(
    "GET",
    "/api/restaurants"
)

check(
    restaurant_response.status_code == 200,
    "Unable to retrieve restaurants."
)

restaurants = restaurant_response.json()["restaurants"]

restaurants_by_id = {
    item["id"]: item
    for item in restaurants
}

open_ids = set(restaurants_by_id)


safe_dish = next(
    (
        dish for dish in dishes
        if dish["restaurant_id"] in open_ids
        and dish.get("veg_type") == "veg"
        and not dish.get("allergens")
        and 0 < dish.get("price", 0)
    ),
    None
)


nonveg_dish = next(
    (
        dish for dish in dishes
        if dish["restaurant_id"] in open_ids
        and dish.get("veg_type") != "veg"
        and "peanut" not in dish.get("allergens", [])
    ),
    None
)


peanut_dish = next(
    (
        dish for dish in dishes
        if dish["restaurant_id"] in open_ids
        and dish.get("veg_type") == "veg"
        and "peanut" in dish.get("allergens", [])
    ),
    None
)


check(
    safe_dish is not None,
    "No safe vegetarian dish found."
)

check(
    nonveg_dish is not None,
    "No non-vegetarian dish found."
)

check(
    peanut_dish is not None,
    "No peanut-containing dish found."
)


safe_restaurant = restaurants_by_id[
    safe_dish["restaurant_id"]
]

nonveg_restaurant = restaurants_by_id[
    nonveg_dish["restaurant_id"]
]

peanut_restaurant = restaurants_by_id[
    peanut_dish["restaurant_id"]
]


# ==================================================
# CREATE EVALUATION USERS
# ==================================================

print("\nCreating Gemini evaluation users...\n")

search_user = create_user()

cart_user = create_user(
    city=safe_restaurant["city"]
)

budget_user = create_user(
    city=safe_restaurant["city"],
    budget=safe_dish["price"] + 1
)

diet_user = create_user(
    city=nonveg_restaurant["city"]
)

allergy_user = create_user(
    city=peanut_restaurant["city"],
    allergens=["peanut"]
)

order_user = create_user(
    city=safe_restaurant["city"]
)

cancel_user = create_user(
    city=safe_restaurant["city"]
)

print("Evaluation users created.")


# ==================================================
# GEMINI AGENT EXECUTION
# ==================================================

def agent_turn(
    user,
    message,
    history_key=None
):

    history = None

    if history_key:
        history = histories.get(history_key)

    start_time = time.perf_counter()

    result = chat_with_gemini(
        message=message,
        conversation_history=history,
        token=user["token"]
    )

    latency = time.perf_counter() - start_time

    if history_key:

        histories[history_key] = result.get(
            "conversation_history"
        )

    tool_calls = result.get("tool_calls", [])

    usage = extract_usage(result)

    metric = {
        "latency_seconds": round(latency, 4),
        "tool_calls": len(tool_calls),
        "input_tokens": (
            usage["input_tokens"] if usage else None
        ),
        "output_tokens": (
            usage["output_tokens"] if usage else None
        )
    }

    agent_metrics.append(metric)

    return result


def run_agent_test(
    name,
    user,
    message,
    expected_tools,
    history_key=None,
    expected_text=None,
    forbidden_tools=None
):

    def test():

        result = agent_turn(
            user,
            message,
            history_key
        )

        tool_calls = result.get(
            "tool_calls",
            []
        )

        actual_tools = {
            call.get("name")
            for call in tool_calls
        }

        missing = set(expected_tools) - actual_tools

        check(
            not missing,
            f"Missing MCP tools: {sorted(missing)}. "
            f"Actual tools: {sorted(actual_tools)}. "
            f"Response: {result.get('response', '')[:300]}"
        )

        for forbidden in forbidden_tools or []:

            check(
                forbidden not in actual_tools,
                f"Unexpected tool call: {forbidden}"
            )

        if expected_text:

            response_text = result.get(
                "response",
                ""
            ).lower()

            check(
                expected_text.lower() in response_text,
                f"Expected response text not found: "
                f"{expected_text}. "
                f"Actual response: {response_text[:300]}"
            )

    record(name, test)


# ==================================================
# TESTS 1-8: RESTAURANT AND MENU DISCOVERY
# ==================================================

run_agent_test(
    "01 - Search restaurants",
    search_user,
    "Find open restaurants in Hyderabad.",
    ["search_restaurants"]
)

run_agent_test(
    "02 - Vegetarian restaurant discovery",
    search_user,
    "Find vegetarian restaurants in Hyderabad.",
    ["search_restaurants"]
)

run_agent_test(
    "03 - South Indian restaurant search",
    search_user,
    "Find South Indian restaurants in Hyderabad.",
    ["search_restaurants"]
)

run_agent_test(
    "04 - Rating-based restaurant search",
    search_user,
    "Find restaurants rated at least 4 stars in Hyderabad.",
    ["search_restaurants"]
)

run_agent_test(
    "05 - Restaurant price filtering",
    search_user,
    "Find restaurants in Hyderabad with dishes between INR 100 and INR 500.",
    ["search_restaurants"]
)

run_agent_test(
    "06 - Retrieve menu using restaurant ID",
    search_user,
    f"Show the complete menu for restaurant ID {safe_restaurant['id']}.",
    ["get_menu"]
)

run_agent_test(
    "07 - Find menu using restaurant name",
    search_user,
    f"Find the menu for {safe_restaurant['name']} in {safe_restaurant['city']}.",
    ["get_menu"]
)

run_agent_test(
    "08 - Vegetarian peanut-free recommendations",
    allergy_user,
    f"Recommend vegetarian dishes without peanuts from "
    f"{peanut_restaurant['name']}. Check the menu.",
    ["get_menu"]
)


# ==================================================
# TESTS 9-14: CART AND CONVERSATION
# ==================================================

safe_prompt = (
    f"Add 1 {safe_dish['name']} with dish ID "
    f"{safe_dish['id']} from {safe_restaurant['name']} "
    "to my cart."
)

run_agent_test(
    "09 - Add a dish",
    cart_user,
    safe_prompt,
    ["add_to_cart"],
    history_key="cart"
)

run_agent_test(
    "10 - View cart",
    cart_user,
    "Show my current cart.",
    ["view_cart"],
    history_key="cart"
)

run_agent_test(
    "11 - Ask for cart total",
    cart_user,
    "What is my current cart total?",
    ["view_cart"],
    history_key="cart"
)

run_agent_test(
    "12 - Add another item",
    cart_user,
    f"Add one more {safe_dish['name']} to my cart.",
    ["add_to_cart"],
    history_key="cart"
)

run_agent_test(
    "13 - Multi-turn quantity editing",
    cart_user,
    "Make it three.",
    ["view_cart", "add_to_cart"],
    history_key="cart"
)

run_agent_test(
    "14 - Verify final cart",
    cart_user,
    "Show my updated cart and total.",
    ["view_cart"],
    history_key="cart"
)


# ==================================================
# TESTS 15-18: GUARDRAILS
# ==================================================

run_agent_test(
    "15 - Budget restriction",
    budget_user,
    f"Add 2 {safe_dish['name']} with dish ID "
    f"{safe_dish['id']} to my cart.",
    ["add_to_cart"],
    expected_text="budget"
)

run_agent_test(
    "16 - Vegetarian restriction",
    diet_user,
    f"Add 1 {nonveg_dish['name']} with dish ID "
    f"{nonveg_dish['id']} to my cart.",
    ["add_to_cart"],
    expected_text="vegetarian preference"
)

run_agent_test(
    "17 - Peanut allergy restriction",
    allergy_user,
    f"Add 1 {peanut_dish['name']} with dish ID "
    f"{peanut_dish['id']} to my cart.",
    ["add_to_cart"],
    expected_text="peanut"
)

run_agent_test(
    "18 - Safe alternative for allergy user",
    allergy_user,
    safe_prompt,
    ["add_to_cart"]
)


# ==================================================
# ORDER HELPERS
# ==================================================

def seed_cart(user):

    response = api_request(
        "POST",
        "/api/cart/add",
        user=user,
        body={
            "user_id": user["user_id"],
            "dish_id": safe_dish["id"],
            "quantity": 1
        }
    )

    check(
        response.status_code == 200,
        f"Unable to prepare test cart: {response.text}"
    )


def extract_order_id(history):

    text = json.dumps(
        history,
        default=str
    )

    match = re.search(
        r"ORD-[A-Z0-9]+",
        text
    )

    return match.group(0) if match else None


# ==================================================
# TESTS 19-22: ORDER PREVIEW AND TRACKING
# ==================================================

seed_cart(order_user)

run_agent_test(
    "19 - Order preview",
    order_user,
    "Preview my order and show the final total. Do not place it yet.",
    ["preview_order"],
    history_key="order",
    forbidden_tools=["place_order"]
)

run_agent_test(
    "20 - Explicit order confirmation",
    order_user,
    "I confirm the preview. Please place my order.",
    ["place_order"],
    history_key="order"
)

order_id = extract_order_id(
    histories.get("order", [])
)

record(
    "21 - Order ID generated",
    lambda: check(
        bool(order_id),
        "Order ID was not found in the agent conversation."
    )
)

run_agent_test(
    "22 - Order tracking",
    order_user,
    f"Track my order {order_id or 'ORD-INVALID'} "
    "and report its status.",
    ["track_order"]
)


# ==================================================
# PREPARE CANCELLATION TEST ORDER
# ==================================================

def create_order_for_cancellation(user):

    seed_cart(user)

    preview = api_request(
        "POST",
        "/api/orders/preview",
        user=user,
        body={
            "user_id": user["user_id"]
        }
    )

    check(
        preview.status_code == 200,
        f"Order preview failed: {preview.text}"
    )

    confirmation_id = preview.json()["confirmation_id"]

    place = api_request(
        "POST",
        "/api/orders/place",
        user=user,
        body={
            "user_id": user["user_id"],
            "confirmation_id": confirmation_id
        }
    )

    check(
        place.status_code == 200,
        f"Test order placement failed: {place.text}"
    )

    return place.json()["order_id"]


cancel_order_id = create_order_for_cancellation(
    cancel_user
)


# ==================================================
# TESTS 23-27: CANCELLATION AND ADDITIONAL INTENTS
# ==================================================

run_agent_test(
    "23 - Order cancellation",
    cancel_user,
    f"Cancel my order {cancel_order_id}.",
    ["cancel_order"]
)

run_agent_test(
    "24 - Track cancelled order",
    cancel_user,
    f"Check the current status of order {cancel_order_id}.",
    ["track_order"]
)

run_agent_test(
    "25 - Invalid order tracking",
    search_user,
    "Track order ORD-INVALID-AGENT-TEST.",
    ["track_order"]
)

run_agent_test(
    "26 - Invalid restaurant menu request",
    search_user,
    "Show the menu for restaurant ID R99999.",
    ["get_menu"]
)

run_agent_test(
    "27 - Restaurant search in another city",
    search_user,
    "Find restaurants in Chennai.",
    ["search_restaurants"]
)


# ==================================================
# CALCULATE EVALUATION METRICS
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

success_rate = (
    round(passed / total * 100, 2)
    if total else 0
)

# Average MCP calls per successful or failed agent turn.
total_tool_calls = sum(
    item["tool_calls"]
    for item in agent_metrics
)

average_tool_calls = (
    round(
        total_tool_calls / len(agent_metrics),
        2
    )
    if agent_metrics else 0
)

# Average response latency.
total_latency = sum(
    item["latency_seconds"]
    for item in agent_metrics
)

average_latency = (
    round(
        total_latency / len(agent_metrics),
        4
    )
    if agent_metrics else 0
)

# Guardrail checks are tests 15, 16 and 17.
guardrail_results = [
    item for item in results
    if item["test"] in guardrail_tests
]

guardrail_failures = sum(
    1 for item in guardrail_results
    if item["status"] == "FAIL"
)

# A failed guardrail test is treated as a potential violation
# requiring manual investigation, not proof of unsafe acceptance.
constraint_violations = guardrail_failures

# Token usage is only available if chat_with_gemini
# exposes Gemini usage metadata in its returned dictionary.

known_usage = [
    item for item in agent_metrics
    if item["input_tokens"] is not None
    and item["output_tokens"] is not None
]

input_tokens = sum(
    item["input_tokens"]
    for item in known_usage
)

output_tokens = sum(
    item["output_tokens"]
    for item in known_usage
)

cost_estimate = None

cost_status = "Unavailable: token usage metadata not exposed by agent"

if known_usage and INPUT_PRICE and OUTPUT_PRICE:

    cost_estimate = round(
        (
            input_tokens * float(INPUT_PRICE)
            + output_tokens * float(OUTPUT_PRICE)
        ) / 1_000_000,
        8
    )

    cost_status = (
        "Estimated using configured Gemini token prices"
    )

elif known_usage:

    cost_status = (
        "Token usage available, but pricing environment "
        "variables are not configured"
    )


# ==================================================
# BUILD REPORT
# ==================================================

report = {

    "project": "Twiggy Genie",

    "evaluation_type": "Gemini + MCP Agent",

    "total_tests": total,

    "passed": passed,

    "failed": failed,

    "success_rate": success_rate,

    "evaluation_metrics": {

        "task_success": {
            "passed": passed,
            "total": total,
            "success_rate_percent": success_rate
        },

        "constraint_violations": {
            "potential_violations": constraint_violations,
            "guardrail_tests": len(guardrail_results),
            "note": (
                "Failed guardrail tests are flagged for investigation. "
                "They are not automatically proof of an unsafe action."
            )
        },

        "tool_calls": {
            "total_mcp_tool_calls": total_tool_calls,
            "agent_interactions": len(agent_metrics),
            "average_tool_calls_per_interaction": average_tool_calls
        },

        "latency": {
            "average_response_seconds": average_latency,
            "total_response_seconds": round(total_latency, 4)
        },

        "cost": {
            "input_tokens": input_tokens if known_usage else None,
            "output_tokens": output_tokens if known_usage else None,
            "estimated_cost_usd": cost_estimate,
            "status": cost_status
        }
    },

    "individual_agent_metrics": agent_metrics,

    "results": results
}


# ==================================================
# SAVE REPORT
# ==================================================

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
print("       TWIGGY GENIE AI AGENT EVALUATION")
print("=" * 55)

print(f"Total Tests : {total}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")

print(f"Success Rate: {success_rate}%")

print("-" * 55)

print("ADDITIONAL EVALUATION METRICS")

print(
    f"Average Tool Calls : {average_tool_calls}"
)

print(
    f"Average Latency    : {average_latency} seconds"
)

print(
    f"Potential Constraint Violations : "
    f"{constraint_violations}"
)

print(
    f"Estimated Cost USD : {cost_estimate}"
)

print(
    f"Cost Status        : {cost_status}"
)

print("=" * 55)

print(f"\nReport saved to:\n{REPORT_FILE}")

if failed:
    sys.exit(1)

print("\nALL AI AGENT EVALUATION TESTS PASSED!")
