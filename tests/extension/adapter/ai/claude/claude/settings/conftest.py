from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


@pytest.fixture
def project_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


@pytest.fixture
def adapter() -> ClaudeCodeAdapter:
    return ClaudeCodeAdapter()


@pytest.fixture
def renderer(adapter: ClaudeCodeAdapter) -> TemplateRenderer:
    return TemplateRenderer(adapter.templates())


@pytest.fixture
def harness_settings(renderer: TemplateRenderer, project_config: HarnessConfig) -> Dict[str, JsonValue]:
    parsed = json.loads(renderer.render("claude-code/settings", project_config).text)
    assert isinstance(parsed, dict)
    return parsed


@pytest.fixture
def team_settings() -> Dict[str, JsonValue]:
    return {
        "permissions": {"allow": ["Bash(npm test)"]},
        "hooks": {"PreToolUse": [{"matcher": "Write", "hooks": [{"type": "command", "command": "./scripts/lint.sh"}]}]},
    }


@pytest.fixture
def project_root(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    return root


@pytest.fixture
def generate_project(
    adapter: ClaudeCodeAdapter, renderer: TemplateRenderer, project_config: HarnessConfig, project_root: Path
) -> Callable[[bool], Manifest]:
    def generate(without_key_managed: bool) -> Manifest:
        key_paths = adapter.key_managed_paths(AiToolScope.PROJECT)
        batch: List[Tuple[ManagedFile, bytes]] = []
        for spec in adapter.files(project_config, AiToolScope.PROJECT):
            if spec.kind == FileKind.AGENT:
                agent = AgentPackFile().read().agent(AgentKind(spec.template.removeprefix("agent/")))
                assert agent is not None
                text = adapter.render_agent(agent)
            else:
                text = renderer.render(spec.template, project_config).text
            content = text.encode("utf-8")
            if spec.path in key_paths:
                if without_key_managed:
                    continue
                content = SettingsFile().to_text(json.loads(text)).encode("utf-8")
            managed = ManagedFile(
                path=spec.path,
                tool="claude-code",
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
                override=None,
            )
            batch.append((managed, content))
        return Generation(project_root, AiToolScope.PROJECT, "0.1.0").generate(batch)

    return generate
