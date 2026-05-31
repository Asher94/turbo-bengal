"""Sleuth Kit filesystem forensics tool wrappers.

Exposes file listing, file extraction, and partition info as typed functions.
"""
import json

from mcp.server import Server
from mcp.types import TextContent

from src.tools.base import ToolResult, run_tool, validate_path_is_file


def parse_fls_output(raw: str) -> list[dict]:
    """Parse fls output into structured file entries."""
    entries = []
    for line in raw.strip().splitlines():
        if not line.strip():
            continue
        parts = line.split("\t") if "\t" in line else line.split(None, 1)
        entry = {"raw": line.strip()}
        if len(parts) >= 2:
            entry["type_inode"] = parts[0].strip()
            entry["name"] = parts[1].strip()
        entries.append(entry)
    return entries


def parse_mmls_output(raw: str) -> list[dict]:
    """Parse mmls partition table output into structured records."""
    partitions = []
    for line in raw.strip().splitlines():
        if not line.strip() or line.startswith("DOS") or line.startswith("Units"):
            continue
        parts = line.split()
        if len(parts) >= 6 and parts[0].isdigit():
            partitions.append({
                "index": parts[0],
                "slot": parts[1],
                "start": parts[2],
                "end": parts[3],
                "length": parts[4],
                "description": " ".join(parts[5:]),
            })
    return partitions


def register(server: Server):
    @server.call_tool()
    async def list_files(
        arguments: dict,
    ) -> list[TextContent]:
        """List files and directories in a disk image using fls."""
        tool_name = "list_files"
        image_path = arguments.get("image_path", "")
        inode = arguments.get("inode")
        recursive = arguments.get("recursive", False)
        offset = arguments.get("partition_offset")

        try:
            validate_path_is_file(image_path)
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

        cmd = ["fls"]
        if recursive:
            cmd.append("-r")
        if offset:
            cmd.extend(["-o", str(offset)])
        cmd.append(image_path)
        if inode:
            cmd.append(str(inode))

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
                    error=stderr or f"fls exited with code {returncode}",
                ).__dict__),
            )]

        entries = parse_fls_output(stdout)
        return [TextContent(
            type="text",
            text=json.dumps(ToolResult(
                tool_name=tool_name,
                success=True,
                data=entries,
            ).__dict__),
        )]

    @server.call_tool()
    async def list_partitions(
        arguments: dict,
    ) -> list[TextContent]:
        """List partitions in a disk image using mmls."""
        tool_name = "list_partitions"
        image_path = arguments.get("image_path", "")

        try:
            validate_path_is_file(image_path)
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

        cmd = ["mmls", image_path]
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
                    error=stderr or f"mmls exited with code {returncode}",
                ).__dict__),
            )]

        partitions = parse_mmls_output(stdout)
        return [TextContent(
            type="text",
            text=json.dumps(ToolResult(
                tool_name=tool_name,
                success=True,
                data=partitions,
            ).__dict__),
        )]

    @server.call_tool()
    async def extract_file(
        arguments: dict,
    ) -> list[TextContent]:
        """Extract a file from a disk image by inode using icat."""
        tool_name = "extract_file"
        image_path = arguments.get("image_path", "")
        inode = arguments.get("inode")
        output_path = arguments.get("output_path", "")
        offset = arguments.get("partition_offset")

        if not inode:
            return [TextContent(
                type="text",
                text=json.dumps(ToolResult(
                    tool_name=tool_name,
                    success=False,
                    data=None,
                    error="inode is required",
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

        try:
            validate_path_is_file(image_path)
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

        cmd = ["icat"]
        if offset:
            cmd.extend(["-o", str(offset)])
        cmd.extend([image_path, str(inode)])

        try:
            import subprocess
            with open(output_path, "wb") as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    timeout=300,
                )
            if result.returncode != 0:
                return [TextContent(
                    type="text",
                    text=json.dumps(ToolResult(
                        tool_name=tool_name,
                        success=False,
                        data=None,
                        error=result.stderr.decode() if result.stderr else f"icat exited with code {result.returncode}",
                    ).__dict__),
                )]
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

        return [TextContent(
            type="text",
            text=json.dumps(ToolResult(
                tool_name=tool_name,
                success=True,
                data={"extracted_to": output_path, "inode": str(inode)},
            ).__dict__),
        )]
