from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.setup.generation.step.file.file import StepFiles


class TestScopeRenderRules:
    PATHS = (".claude/rules/index.md", "AGENTS.md", "GEMINI.md", ".cursor/rules/index.mdc")

    def _config(self, language: str) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": [language],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": tool, "scope": "project"} for tool in ("claude-code", "codex", "gemini", "cursor")],
            }
        )

    def _init(self, root: Path, config: HarnessConfig) -> Dict[str, bytes]:
        lookup = AdapterLookup()
        out: Dict[str, bytes] = {}
        for adapter in lookup.ai_tools(config, AiToolScope.PROJECT, None):
            for managed, data in StepFiles("0.1.0", lookup).render_harness(config, adapter, AiToolScope.PROJECT, root):
                out[managed.path] = data
        return out

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_an_upgrade_right_after_init_renders_the_same_rules_text(self, tmp_path: Path, language: str) -> None:
        root = tmp_path / "scope"
        root.mkdir()
        config = self._config(language)
        initial = self._init(root, config)
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(config)
        upgraded = {managed.path: data for managed, data in files}
        for path in self.PATHS:
            assert b"hscaffold:rules:start" in initial[path], path
            assert upgraded[path] == initial[path], path
