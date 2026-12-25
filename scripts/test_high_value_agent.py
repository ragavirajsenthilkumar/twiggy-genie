import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agent.gemini_agent import chat_with_gemini

prompts = [
    "I am ready to order. Show my cart and the complete order preview.",
    "YES",
    "YES"
]

for prompt in prompts:
    print("\n" + "=" * 55)
    print("CUSTOMER:", prompt)
    print("=" * 55)

    result = chat_with_gemini(prompt, token=None)
    print("GENIE:", result)
