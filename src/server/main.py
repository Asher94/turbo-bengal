import asyncio
import logging

from mcp.server import Server
from mcp.server.stdio import stdio_server

from src.tools.registry import register_all_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("turbo-bengal")

server = Server("turbo-bengal")

register_all_tools(server)


async def main():
    logger.info("Starting Turbo Bengal MCP server")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream)


if __name__ == "__main__":
    asyncio.run(main())
