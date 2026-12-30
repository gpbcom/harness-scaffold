from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue


@pytest.fixture
def harness() -> Dict[str, JsonValue]:
    return {
        "sandbox_mode": "workspace-write",
        "approval_policy": "on-request",
        "mcp_servers": {"hscaffold": {"command": "hscaffold", "args": ["mcp", "serve"]}},
    }


@pytest.fixture
def team_text() -> str:
    return (
        "# Settings of the team for Codex.\n"
        'model = "team-model"  # the model the team picked\n'
        'file_opener = "vscode"\n'
        "hide_agent_reasoning = true\n"
        "\n"
        "# The server of the team.\n"
        "[mcp_servers.team]\n"
        'command = "team-server"\n'
        "args = [ '--port', '8080' ]  # the port of the team\n"
    )


@pytest.fixture
def team_lines(team_text: str) -> List[str]:
    return [line for line in team_text.splitlines() if line]


@pytest.fixture
def config_path(tmp_path: Path) -> Path:
    return tmp_path / ".codex" / "config.toml"


@pytest.fixture
def team_path(config_path: Path, team_text: str) -> Path:
    config_path.parent.mkdir(parents=True)
    config_path.write_bytes(team_text.encode("utf-8"))
    return config_path
