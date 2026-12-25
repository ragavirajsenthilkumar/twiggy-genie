import asyncio
import requests
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


API_URL = "http://127.0.0.1:8000"
MCP_URL = "http://127.0.0.1:8003/mcp"


def create_test_user():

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

    return response.json()["token"]


async def main():

    token = create_test_user()

    print("Test user created.")
    print("Connecting to MCP server...")

    async with httpx.AsyncClient(

        headers={
            "Authorization": f"Bearer {token}"
        },

        timeout=60

    ) as http_client:

        async with streamable_http_client(

            MCP_URL,

            http_client=http_client

        ) as (read_stream, write_stream):

            async with ClientSession(

                read_stream,
                write_stream

            ) as session:

                await session.initialize()

                print("\nMCP connection successful.")

                tools = await session.list_tools()

                print("\nAvailable MCP tools:")

                for tool in tools.tools:

                    print("-", tool.name)

                print("\nCalling search_restaurants...")

                result = await session.call_tool(

                    "search_restaurants",

                    {
                        "city": "Hyderabad",
                        "open_only": True
                    }

                )

                print("\nIS ERROR:", result.is_error)

                print("\nTOOL RESPONSE:")

                for item in result.content or []:

                    print(
                        getattr(item, "text", str(item))
                    )

                print("\nSTRUCTURED CONTENT:")

                print(
                    getattr(
                        result,
                        "structuredContent",
                        None
                    )
                )


if __name__ == "__main__":

    asyncio.run(main())