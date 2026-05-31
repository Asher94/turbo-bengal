from mcp.server import Server

from src.tools.volatility import register as register_volatility
from src.tools.plaso import register as register_plaso
from src.tools.sleuthkit import register as register_sleuthkit


def register_all_tools(server: Server):
    register_volatility(server)
    register_plaso(server)
    register_sleuthkit(server)
