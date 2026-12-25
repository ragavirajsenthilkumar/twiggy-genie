import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agent.gemini_agent import chat_with_gemini

result = chat_with_gemini(
    "Find Sweet Co 111 in Delhi. Show me its menu and help me order one suitable vegetarian dessert. Do not place the order yet.",
    token=None
)

print("AGENT RESPONSE:")
print(result["response"])

print("\nTOOLS CALLED:")
for call in result.get("tool_calls", []):
    print(call["name"])
