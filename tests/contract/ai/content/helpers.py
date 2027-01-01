from __future__ import annotations

# Standard library imports
import inspect
from pathlib import Path
from typing import Dict, List, Optional, Type, Union

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template

ADAPTERS: Dict[str, Type[AiToolAdapter]] = {
    "claude": ClaudeCodeAdapter,
    "codex": CodexAdapter,
    "gemini": GeminiAdapter,
    "cursor": CursorAdapter,
    "antigravity": AntigravityAdapter,
    "opencode": OpenCodeAdapter,
}
ENGINE = "0.5.0"
RANGE = ">=0.4,<0.6"
VERSION = "1.0.0"

SKILL_NAME = "release-notes"
SKILL_DESCRIPTION = "Write the release notes of a version from its merged changes. Use when a version is released."
SKILL_BODY = "Group the merged changes by their kind, then write one line for each."
SKILL_PATH = f"skills/{SKILL_NAME}/SKILL.md"

HOOK_NAME = "check-format"
HOOK_COMMAND = "lint-tool --check"
HOOK_TIMEOUT_S = 30

TOKEN_NAME = "DOCS_TOKEN"
SERVER_URL = "https://example.invalid/mcp"


def skill_files(body: str = SKILL_BODY) -> Dict[str, str]:
    front = f"---\nname: {SKILL_NAME}\ndescription: {SKILL_DESCRIPTION}\n---\n"
    return {SKILL_PATH: f"{front}\n{body}\n"}


def hook_files(
    event: str = "before-tool", matcher: Optional[List[str]] = None, command: str = HOOK_COMMAND
) -> Dict[str, str]:
    hook = {"name": HOOK_NAME, "event": event, "command": command, "timeout-s": HOOK_TIMEOUT_S}
    if matcher:
        hook["matcher"] = matcher
    return {"hooks.yaml": yaml.safe_dump({"hooks": [hook]}, sort_keys=False)}


def server_files() -> Dict[str, str]:
    servers = [
        {"name": "docs", "command": "docs-server", "args": ["--stdio"], "env": [TOKEN_NAME], "tools": ["search"]},
        {"name": "tracker", "url": SERVER_URL},
    ]
    return {"servers.yaml": yaml.safe_dump({"servers": servers}, sort_keys=False)}


def table(value: JsonValue) -> Dict[str, JsonValue]:
    assert isinstance(value, dict), f"a table is expected: {value!r}"
    return value


def listing(value: JsonValue) -> List[JsonValue]:
    assert isinstance(value, list), f"a list is expected: {value!r}"
    return value


def at(value: JsonValue, *keys: Union[str, int]) -> JsonValue:
    """Give the value under the keys of a parsed file, each a table key or a list position."""
    for key in keys:
        value = listing(value)[key] if isinstance(key, int) else table(value)[key]
    return value


def templates_of(adapter: AiToolAdapter) -> List[Template]:
    """Give the templates of an adapter, its own and those of its section of ``app.yaml``."""
    folder = AdapterLookup().templates_folder(adapter)
    app = AppConfigFile()
    owner = app.owner_of(Path(inspect.getfile(type(adapter))))
    data = app.find(*owner, "templates") if owner else None
    entries = data.get("templates") if isinstance(data, dict) else data
    listed = [
        Template(id=str(at(entry, "id")), version=str(at(entry, "version")), path=folder / str(at(entry, "file")))
        for entry in listing(entries or [])
    ]
    return [*adapter.templates(), *listed]


def rendered_files(root: Path, adapter: AiToolAdapter, config: HarnessConfig) -> Dict[str, str]:
    """Render every file of an adapter at the project scope, with the packs pinned in ``root``."""
    render = AdapterFileRender(root)
    specs = render.files(adapter, config, AiToolScope.PROJECT)
    paths = [spec.path for spec in specs]
    assert len(paths) == len(set(paths)), f"a path is listed twice: {sorted(paths)}"
    templates = templates_of(adapter)
    return {spec.path: render.render(adapter, spec, templates, config) for spec in specs}
