"""Run the real ``guard_role.py`` hook as a child process, as Claude Code does (E-F25-20)."""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

ROLE_NAMES: Tuple[str, ...] = (
    "Architect",
    "Backend Engineer",
    "Frontend Engineer",
    "Test Engineer",
    "Code Reviewer",
    "Release Engineer",
)
APPROVAL_LABEL = "needs-maintainer-approval"


def repo_root() -> Path:
    """Return the root of the repository that holds these tests."""
    return Path(__file__).resolve().parents[3]


def guard_role(
    tool_name: str,
    tool_input: Dict[str, JsonValue],
    role: Optional[str] = None,
    agent_type: Optional[str] = None,
    ci: bool = True,
) -> JsonTypes.Object:
    """Run the hook on one tool call and return its ``hookSpecificOutput``, or an empty dictionary."""
    environment = {key: value for key, value in os.environ.items() if key not in ("HS_HARNESS_MODE", "HS_AGENT_ROLE")}
    if ci:
        environment["HS_HARNESS_MODE"] = "ci"
    if role is not None:
        environment["HS_AGENT_ROLE"] = role
    payload: Dict[str, JsonValue] = {
        "hook_event_name": "PreToolUse",
        "tool_name": tool_name,
        "tool_input": tool_input,
        "cwd": str(repo_root()),
    }
    if agent_type is not None:
        payload["agent_type"] = agent_type
    result = subprocess.run(
        [sys.executable, str(repo_root() / ".claude" / "hooks" / "guard_role.py")],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=environment,
        cwd=repo_root(),
        check=False,
    )
    assert result.returncode == 0, result.stderr
    if not result.stdout.strip():
        return {}
    output: JsonTypes.Object = json.loads(result.stdout)["hookSpecificOutput"]
    return output


def bash(
    command: str,
    role: Optional[str] = None,
    agent_type: Optional[str] = None,
    ci: bool = True,
) -> JsonTypes.Object:
    """Run the hook on one Bash command."""
    return guard_role("Bash", {"command": command}, role=role, agent_type=agent_type, ci=ci)


def denied(decision: JsonTypes.Object) -> bool:
    """Tell whether the hook refused the call."""
    return decision.get("permissionDecision") == "deny"
