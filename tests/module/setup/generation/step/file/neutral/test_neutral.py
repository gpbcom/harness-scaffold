from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.setup.generation.step.file.file import StepFiles

TEAM_LINE = "Read the accounting page before you plan."


class TestStepFilesNeutral:
    def _config(self, tool: str) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": tool, "scope": "project"}],
            }
        )

    def _override(self, root: Path, target: str) -> None:
        path = root / OverrideFolder.DEFAULT_FOLDER / target
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"{OverrideFolder(root).header(target)}\n{TEAM_LINE}\n".encode())

    def _init_files(self, config: HarnessConfig, root: Path) -> Dict[str, bytes]:
        lookup = AdapterLookup()
        adapter = lookup.ai_tools(config, AiToolScope.PROJECT, None)[0]
        files = StepFiles("0.1.0", lookup).render_harness(config, adapter, AiToolScope.PROJECT, root)
        return {managed.path: data for managed, data in files}

    def _scope_files(self, config: HarnessConfig, root: Path) -> Dict[str, bytes]:
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(config)
        return {managed.path: data for managed, data in files}

    @pytest.mark.parametrize(("tool", "folder"), [("claude-code", ".claude/agents/"), ("codex", ".codex/agents/")])
    def test_init_renders_the_same_agent_files_as_an_upgrade_with_the_neutral_override(
        self, tmp_path: Path, tool: str, folder: str
    ) -> None:
        self._override(tmp_path, "agent/planner.md")
        config = self._config(tool)
        initial = {path: data for path, data in self._init_files(config, tmp_path).items() if path.startswith(folder)}
        upgraded = {path: data for path, data in self._scope_files(config, tmp_path).items() if path.startswith(folder)}
        assert initial == upgraded
        planner = [data for path, data in initial.items() if Path(path).stem == "planner"]
        assert len(planner) == 1
        assert TEAM_LINE.encode() in planner[0]

    @pytest.mark.parametrize(
        ("tool", "path"),
        [("claude-code", ".claude/skills/ticket-plan/SKILL.md"), ("codex", ".agents/skills/ticket-plan/SKILL.md")],
    )
    def test_init_renders_the_same_skill_file_as_an_upgrade_with_the_neutral_override(
        self, tmp_path: Path, tool: str, path: str
    ) -> None:
        self._override(tmp_path, "skill/ticket-plan/SKILL.md")
        config = self._config(tool)
        initial = self._init_files(config, tmp_path)[path]
        assert initial == self._scope_files(config, tmp_path)[path]
        assert TEAM_LINE.encode() in initial
