import json
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ToolResult:
    tool_name: str
    success: bool
    data: dict | list | None
    error: str | None = None
    raw_output: str | None = None


def run_tool(command: list[str], timeout: int = 300) -> tuple[str, str, int]:
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return result.stdout, result.stderr, result.returncode


def validate_path_exists(path: str) -> Path:
    p = Path(path)
    if not p.exists():
        raise ValueError(f"Path does not exist: {path}")
    return p


def validate_path_is_file(path: str) -> Path:
    p = validate_path_exists(path)
    if not p.is_file():
        raise ValueError(f"Path is not a file: {path}")
    return p
