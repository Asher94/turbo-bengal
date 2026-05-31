"""Plaso/log2timeline super-timeline tool wrappers.

Exposes timeline extraction and filtering as typed functions.
"""
import json

from mcp.server import Server
from mcp.types import TextContent

from src.tools.base import ToolResult, run_tool, validate_path_exists


def register(server: Server):
    @server.call_tool()
    async def extract_timeline(
        arguments: dict,
    ) -> list[TextContent]:
        """Extract a super-timeline from a disk image or directory using log2timeline."""
        tool_name = "extract_timeline"
        source_path = arguments.get("source_path", "")
        output_path = arguments.get("output_path", "")
        parsers = arguments.get("parsers")

        try:
            validate_path_exists(source_path)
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

        if not output_path:
            return [TextContent(
                type="text",
                text=json.dumps(ToolResult(
                    tool_name=tool_name,
                    success=False,
                    data=None,
                    error="output_path is required",
                ).__dict__),
            )]

        cmd = ["log2timeline.py"]
        if parsers:
            cmd.extend(["--parsers", parsers])
        cmd.extend([output_path, source_path])

        try:
            stdout, stderr, returncode = run_tool(cmd, timeout=600)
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

        success = returncode == 0
        return [TextContent(
            type="text",
            text=json.dumps(ToolResult(
                tool_name=tool_name,
                success=success,
                data={"output_file": output_path} if success else None,
                error=stderr if not success else None,
                raw_output=stdout[:2000] if stdout else None,
            ).__dict__),
        )]

    @server.call_tool()
    async def filter_timeline(
        arguments: dict,
    ) -> list[TextContent]:
        """Filter and sort a plaso storage file using psort."""
        tool_name = "filter_timeline"
        plaso_path = arguments.get("plaso_path", "")
        output_path = arguments.get("output_path", "")
        time_slice = arguments.get("time_slice")
        output_format = arguments.get("output_format", "dynamic")

        try:
            validate_path_exists(plaso_path)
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

        cmd = ["psort.py", "-o", output_format]
        if output_path:
            cmd.extend(["-w", output_path])
        if time_slice:
            cmd.extend(["--slice", time_slice])
        cmd.append(plaso_path)

        try:
            stdout, stderr, returncode = run_tool(cmd, timeout=600)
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

        success = returncode == 0
        return [TextContent(
            type="text",
            text=json.dumps(ToolResult(
                tool_name=tool_name,
                success=success,
                data={"output_file": output_path} if success and output_path else None,
                error=stderr if not success else None,
                raw_output=stdout[:2000] if stdout else None,
            ).__dict__),
        )]
