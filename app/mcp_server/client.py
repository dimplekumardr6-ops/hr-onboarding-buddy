import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json


server = StdioServerParameters(
    command=sys.executable,
    args=["-m", "app.mcp_server.server"]
)


async def get_leave_balance(employee_id: str):

    async with stdio_client(server) as (read, write):

        async with ClientSession(read, write) as session:

            """
            stdio_client() starts the server and establishes STDIO streams.

            ClientSession() creates the MCP communication session.

            session.initialize() completes the MCP handshake before tool calls.
            """
            await session.initialize()

            result = await session.call_tool(
                "get_leave_balance",
                {"employee_id": employee_id}
            )

            data = json.loads(result.content[0].text)

            return data


async def main():

    result = await get_leave_balance("EMP_81")

    print(result)


if __name__ == "__main__":
    asyncio.run(main())