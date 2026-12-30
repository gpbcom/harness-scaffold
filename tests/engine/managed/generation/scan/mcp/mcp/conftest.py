from __future__ import annotations

# Standard library imports
import io
import json
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe

Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]


@pytest.fixture
def terminal(monkeypatch: pytest.MonkeyPatch) -> Terminal:
    def build(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment = {"TERM": "xterm-256color", "COLUMNS": "500", "NO_COLOR": "1"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
        return TerminalConsole(probe), out

    return build


@pytest.fixture
def mcp_json() -> Callable[..., str]:
    def build(**servers: JsonValue) -> str:
        return json.dumps({"mcpServers": {name.replace("_", "-"): entry for name, entry in servers.items()}})

    return build


@pytest.fixture
def server_files() -> Dict[str, str]:
    stdio = {"command": "npx", "args": ["-y", "notes@1.2.3"], "env": {"NOTES_HOME": "${NOTES_HOME}"}}
    remote = {"url": "https://mcp.example.com/mcp", "headers": {"Authorization": "${TOKEN}"}}
    return {
        ".mcp.json": json.dumps({"mcpServers": {"zulu": {"type": "http", **remote}, "alpha": stdio}}),
        ".codex/config.toml": (
            'model = "example"\n\n'
            "[mcp_servers.zulu]\n"
            'url = "https://mcp.example.com/mcp"\n'
            'http_headers = { Authorization = "${TOKEN}" }\n\n'
            "[mcp_servers.alpha]\n"
            'command = "npx"\n'
            'args = ["-y", "notes@1.2.3"]\n'
            'env = { NOTES_HOME = "${NOTES_HOME}" }\n'
            'enabled_tools = ["read", "search"]\n'
        ),
        ".gemini/settings.json": json.dumps(
            {
                "theme": "dark",
                "mcpServers": {
                    "zulu": {"httpUrl": remote["url"], "headers": remote["headers"]},
                    "alpha": stdio,
                },
            }
        ),
        ".agents/mcp_config.json": json.dumps(
            {"mcpServers": {"zulu": {"serverUrl": remote["url"], "headers": remote["headers"]}, "alpha": stdio}}
        ),
        ".cursor/mcp.json": json.dumps({"mcpServers": {"zulu": remote, "alpha": stdio}}),
        ".grok/config.toml": (
            "[mcp_servers.zulu]\n"
            'url = "https://mcp.example.com/mcp"\n'
            'headers = { Authorization = "${TOKEN}" }\n\n'
            "[mcp_servers.alpha]\n"
            'command = "npx"\n'
            'args = ["-y", "notes@1.2.3"]\n'
            'env = { NOTES_HOME = "${NOTES_HOME}" }\n'
        ),
        "opencode.json": json.dumps(
            {
                "mcp": {
                    "zulu": {"type": "remote", "url": remote["url"], "headers": remote["headers"]},
                    "alpha": {
                        "type": "local",
                        "command": ["npx", "-y", "notes@1.2.3"],
                        "environment": {"NOTES_HOME": "${NOTES_HOME}"},
                    },
                }
            }
        ),
    }
