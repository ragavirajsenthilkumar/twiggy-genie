import os
import asyncio
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():
    token = os.getenv("TWIGGY_TOKEN")

    if not token:
        print("Bearer token missing")
        return

    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {token}"}
    ) as http_client:

        async with streamable_http_client(
            "http://127.0.0.1:8003/mcp",
            http_client=http_client
        ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    "search_restaurants",
                    arguments={
                        "city": "Delhi",
                        "open_only": True
                    }
                )

                print("MCP SEARCH RESULT:")
                for item in result.content:
                    if hasattr(item, "text"):
                        print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
