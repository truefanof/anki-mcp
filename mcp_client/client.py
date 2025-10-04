# Create server parameters for stdio connection
import asyncio
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_ollama import ChatOllama

from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent

llm = ChatOllama(
    model="gemma3:1b",
    temperature=0
)
server_path = (Path(__file__).resolve().parent.parent / "mcp_server" / "server.py").resolve()
print(server_path)

server_params = StdioServerParameters(
    command="python",
    # Make sure to update to the full absolute path to your math_server.py file
    args=[str(server_path)],
)


async def create_agent():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # Get tools
            tools = await load_mcp_tools(session)
            print(tools)
            # Create and run the agent
            # agent = create_react_agent(llm, tools)
            # return agent


if __name__ == "__main__":
    asyncio.run(create_agent())
