
import sys
import os
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.agent.gemini_agent import chat_with_gemini


def main():

    print("=" * 60)
    print("TWIGGY GENIE - HIGH VALUE ORDER CONFIRMATION TEST")
    print("=" * 60)

    # Read evaluation token
    token = os.getenv("TWIGGY_TOKEN")

    if not token:
        print("ERROR: TWIGGY_TOKEN is missing.")
        print("Generate an evaluation token before running this test.")
        return

    # Preserve conversation between customer messages
    conversation_history = []

    prompts = [
        "I am ready to order. Show my cart and the complete order preview.",
        "YES",
        "YES"
    ]

    for prompt in prompts:

        print("\n" + "=" * 55)
        print("CUSTOMER:", prompt)
        print("=" * 55)

        try:

            result = chat_with_gemini(
                message=prompt,
                conversation_history=conversation_history,
                token=token
            )

            # Preserve conversation history
            conversation_history = result.get(
                "conversation_history",
                conversation_history
            )

            print("GENIE:", result.get("response"))

            print("\nTOOL CALLS:")
            for tool in result.get("tool_calls", []):
                print(tool)

        except Exception as error:

            print("TEST ERROR:", str(error))
            return

    print("\n" + "=" * 60)
    print("TEST CONVERSATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()