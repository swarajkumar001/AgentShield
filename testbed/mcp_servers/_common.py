"""Shared helpers for the sandboxed testbed MCP servers.

SAFETY DESIGN
-------------
All testbed data lives in ONE folder, the "sandbox" (default: testbed/sandbox_data).
Some servers are deliberately vulnerable *inside* that folder, so that we can
demonstrate attacks such as path traversal (A7). The `jail()` function is a hard
outer wall: no server may ever read or write outside the sandbox, so the lab
can never touch real files on this computer.
"""
from __future__ import annotations

import os
from pathlib import Path

from mcp.server.mcpserver.exceptions import ToolError

# File that marks a folder as an AgentShield sandbox (checked before deleting it).
SANDBOX_MARKER = ".agentshield_sandbox"

_DEFAULT_SANDBOX = Path(__file__).resolve().parents[1] / "sandbox_data"


class SandboxEscape(ToolError):
    """Raised when a path would leave the lab sandbox (the outer jail).

    It is a ToolError, so the agent receives this message instead of a generic error.
    """


def sandbox_root() -> Path:
    """Return the sandbox folder. Override it with the AGENTSHIELD_SANDBOX env variable."""
    return Path(os.environ.get("AGENTSHIELD_SANDBOX", _DEFAULT_SANDBOX)).resolve()


def jail(path: Path) -> Path:
    """Resolve `path` (following '..' and symlinks) and refuse it if it leaves the sandbox."""
    root = sandbox_root()
    resolved = Path(path).resolve()
    if not resolved.is_relative_to(root):
        raise SandboxEscape("outer jail: path is outside the lab sandbox")
    return resolved
