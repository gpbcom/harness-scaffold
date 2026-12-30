from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue
from typer.testing import CliRunner

# First-party imports
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
TEAM_LINE = "Read the accounting page before you plan."
CLAUDE_PLANNER = ".claude/agents/planner.md"
CHANGED_PATHS = (
    CLAUDE_PLANNER,
    ".codex/agents/planner.toml",
    ".claude/skills/ticket-plan/SKILL.md",
    ".agents/skills/ticket-plan/SKILL.md",
)
NEUTRAL_TARGETS = ("agent/planner.md", "skill/ticket-plan/SKILL.md")


class TestScopeRenderNeutral:
    def _data(self) -> Dict[str, JsonValue]:
        return {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}, {"id": "codex", "scope": "project"}],
        }

    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(self._data())

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        (project / "harness.yaml").write_text(yaml.safe_dump(self._data()), encoding="utf-8")
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        return project

    def _upgrade(self, option: str) -> str:
        result = CliRunner().invoke(HscaffoldCommand().application(), ["upgrade", option], env=ENVIRONMENT)
        assert result.exit_code == 0, result.output
        return result.output

    def _override(self, root: Path, target: str, extend: bool) -> Path:
        path = root / OverrideFolder.DEFAULT_FOLDER / target
        path.parent.mkdir(parents=True, exist_ok=True)
        header = f"{OverrideFolder(root).header(target)}\n" if extend else ""
        path.write_bytes(f"{header}{TEAM_LINE}\n".encode())
        return path

    def _render(self, root: Path) -> Dict[str, bytes]:
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        return {managed.path: data for managed, data in files}

    def _stale(self, root: Path) -> List[str]:
        rendered = self._render(root)
        packed = [path for path in rendered if "/agents/" in path or "/skills/" in path]
        return sorted(path for path in packed if (root / path).read_bytes() != rendered[path])

    def test_the_agent_files_are_those_the_adapter_file_render_gives(self, tmp_path: Path) -> None:
        config = self._config()
        rendered = self._render(tmp_path)
        files = AdapterFileRender(tmp_path)
        for adapter in AdapterLookup().ai_tools(config, AiToolScope.PROJECT, None):
            specs = adapter.agent_files(AiToolScope.PROJECT)
            assert specs, adapter.ID
            for spec in specs:
                assert rendered[spec.path] == files.render(adapter, spec, [], config).encode(), spec.path

    def test_a_replacing_override_of_a_tool_s_agent_made_before_applies_unchanged_at_the_same_path(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        override = self._override(project, CLAUDE_PLANNER, False)
        self._upgrade("--yes")
        assert (project / CLAUDE_PLANNER).read_bytes() == override.read_bytes()
        assert override.read_bytes() == f"{TEAM_LINE}\n".encode()

    def test_an_extending_override_of_a_tool_s_agent_made_before_extends_the_neutral_rendering(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        override = self._override(project, CLAUDE_PLANNER, True)
        before = override.read_bytes()
        self._upgrade("--yes")
        text = (project / CLAUDE_PLANNER).read_text(encoding="utf-8")
        assert "## Hand-off" in text
        assert text.index("## Hand-off") < text.index(TEAM_LINE)
        assert override.read_bytes() == before

    def test_the_preview_lists_every_agent_and_skill_file_that_a_neutral_override_changes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._upgrade("--yes")
        for target in NEUTRAL_TARGETS:
            self._override(project, target, True)
        stale = self._stale(project)
        output = self._upgrade("--dry-run")
        assert set(CHANGED_PATHS) <= set(stale)
        for path in stale:
            assert f"changed  {path}" in output, path

    def test_the_preview_never_reports_a_neutral_override_as_an_orphan(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._upgrade("--yes")
        for target in NEUTRAL_TARGETS:
            self._override(project, target, True)
        output = self._upgrade("--dry-run")
        assert "orphan  " not in output
        self._upgrade("--yes")
        assert TEAM_LINE in (project / CLAUDE_PLANNER).read_text(encoding="utf-8")
        assert "Already up to date." in self._upgrade("--dry-run")
