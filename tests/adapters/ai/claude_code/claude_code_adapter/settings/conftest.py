from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.adapters.ai.claude_code.claude_code_adapter import ClaudeCodeAdapter
from hscaffold.managed.generations.generation import Generation
from hscaffold.managed.settings.settings_file import SettingsFile
from hscaffold.managed.templates.template_renderer import TemplateRenderer
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.manifests.manifest import Manifest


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
            rendered = renderer.render(spec.template, project_config)
            content = rendered.text.encode("utf-8")
            if spec.path in key_paths:
                if without_key_managed:
                    continue
                content = SettingsFile().to_text(json.loads(rendered.text)).encode("utf-8")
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
