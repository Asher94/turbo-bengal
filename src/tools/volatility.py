"""Volatility 3 memory forensics tool wrappers.

Exposes typed functions for memory analysis instead of raw shell access.
The agent calls these functions, not arbitrary vol.py commands.
"""
import json
import csv
import io

from mcp.server import Server
from mcp.types import TextContent

from src.tools.base import ToolResult, run_tool, validate_path_is_file

SUPPORTED_PLUGINS = {
    "pslist": "windows.pslist.PsList",
    "psscan": "windows.psscan.PsScan",
    "netscan": "windows.netscan.NetScan",
    "malfind": "windows.malfind.Malfind",
    "cmdline": "windows.cmdline.CmdLine",
    "handles": "windows.handles.Handles",
    "dlllist": "windows.dlllist.DllList",
    "svcscan": "windows.svcscan.SvcScan",
}


def parse_vol_output(raw: str) -> list[dict]:
    """Parse Volatility's default text table output into structured records."""
    lines = raw.strip().splitlines()
    if len(lines) < 2:
        return []

    header_line = None
    data_start = 0
    for i, line in enumerate(lines):
        if line.startswith("PID") or line.startswith("Offset") or "\t" in line:
            header_line = i
            data_start = i + 1
            break

    if header_line is None:
        return [{"raw": line} for line in lines]

    headers = lines[header_line].split("\t")
    records = []
    for line in lines[data_start:]:
        if not line.strip():
            continue
        values = line.split("\t")
        record = {}
        for j, header in enumerate(headers):
            record[header.strip()] = values[j].strip() if j < len(values) else ""
        records.append(record)
    return records


def register(server: Server):
    @server.call_tool()
    async def analyze_memory(
        arguments: dict,
    ) -> list[TextContent]:
        tool_name = "analyze_memory"
        dump_path = arguments.get("dump_path", "")
        plugin = arguments.get("plugin", "pslist")
        pid_filter = arguments.get("pid_filter")

        if plugin not in SUPPORTED_PLUGINS:
            return [TextContent(
                type="text",
                text=json.dumps(ToolResult(
                    tool_name=tool_name,
                    success=False,
                    data=None,
                    error=f"Unsupported plugin: {plugin}. Supported: {list(SUPPORTED_PLUGINS.keys())}",
                ).__dict__),
            )]

        try:
            validate_path_is_file(dump_path)
        except ValueError as e:
            return [TextContent(
                type="text",
                text=json.dumps(ToolResult(
                    tool_name=tool_name,
                    success=False,
                    data=None,
                    error=str(e),
                ).__dict__),
            )]

        vol_plugin = SUPPORTED_PLUGINS[plugin]
        cmd = ["vol", "-f", dump_path, vol_plugin]
        if pid_filter is not None:
            cmd.extend(["--pid", str(pid_filter)])

        try:
            stdout, stderr, returncode = run_tool(cmd)
        except Exception as e:
            return [TextContent(
                type="text",
                text=json.dumps(ToolResult(
                    tool_name=tool_name,
                    success=False,
                    data=None,
                    error=f"Execution failed: {e}",
                ).__dict__),
            )]

        if returncode != 0:
            return [TextContent(
                type="text",
                text=json.dumps(ToolResult(
                    tool_name=tool_name,
                    success=False,
                    data=None,
                    error=stderr or f"vol exited with code {returncode}",
                    raw_output=stdout[:2000] if stdout else None,
                ).__dict__),
            )]

        records = parse_vol_output(stdout)
        return [TextContent(
            type="text",
            text=json.dumps(ToolResult(
                tool_name=tool_name,
                success=True,
                data=records,
            ).__dict__),
        )]
