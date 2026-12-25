import sys
import requests
import traceback

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.agent.gemini_agent import chat_with_gemini

API_URL = "http://127.0.0.1:8000"

print("Creating diagnostic user...")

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

response.raise_for_status()

user_data = response.json()
token = user_data["token"]

print("Diagnostic user created.")
print("Testing Gemini and MCP connection...")

try:

    result = chat_with_gemini(
        message="Find open restaurants in Hyderabad.",
        conversation_history=None,
        token=token
    )

    print("\nAGENT RESPONSE:")
    print(result["response"])

    print("\nMCP TOOL CALLS:")
    print(result["tool_calls"])

except BaseException as error:

    print("\nDETAILED ERROR:")
    traceback.print_exception(
        type(error),
        error,
        error.__traceback__
    )