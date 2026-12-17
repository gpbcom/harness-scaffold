from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.module.setup.generation.step.file.file import StepFiles


class TestStepFilesRules:
    PATHS: Dict[str, str] = {
        "claude-code": ".claude/rules/index.md",
        "codex": "AGENTS.md",
        "gemini": "GEMINI.md",
        "cursor": ".cursor/rules/index.mdc",
    }
    START: str = "<!-- hscaffold:rules:start -->"
    END: str = "<!-- hscaffold:rules:end -->"

    def _config(self, tools: List[str], language: str = "python", scope: str = "project") -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": [language],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": tool, "scope": scope} for tool in tools],
            }
        )

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "scope"
        root.mkdir(exist_ok=True)
        return root

    def _render(self, tmp_path: Path, config: HarnessConfig, scope: AiToolScope = AiToolScope.PROJECT) -> Dict:
        lookup = AdapterLookup()
        root = self._root(tmp_path)
        batch = []
        for adapter in lookup.ai_tools(config, scope, None):
            batch.extend(StepFiles("0.1.0", lookup).render_harness(config, adapter, scope, root))
        return {managed.path: (managed, data) for managed, data in batch}

    def test_every_chosen_tool_gets_the_rules_block_with_the_python_rules(self, tmp_path: Path) -> None:
        config = self._config(["claude-code", "codex", "gemini", "cursor"])
        files = self._render(tmp_path, config)
        for path in self.PATHS.values():
            assert path in files, path
            text = files[path][1].decode("utf-8")
            assert self.START in text
            assert "## Rules" in text
            assert self.END in text
            assert "- **python:one-class-per-file**" in text

    def test_the_cursor_rules_file_is_a_managed_rule_of_the_rules_template(self, tmp_path: Path) -> None:
        files = self._render(tmp_path, self._config(["claude-code", "codex", "gemini", "cursor"]))
        managed, _ = files[".cursor/rules/index.mdc"]
        assert managed.kind == ManagedFileKind.RULE
        assert managed.template == "rules"

    def test_the_four_paths_are_listed_in_the_manifest_once_written(self, tmp_path: Path) -> None:
        files = self._render(tmp_path, self._config(["claude-code", "codex", "gemini", "cursor"]))
        out = tmp_path / "out"
        out.mkdir()
        manifest = Generation(out, AiToolScope.PROJECT, "0.0.0").generate(list(files.values()))
        listed = [entry.path for entry in manifest.files]
        for path in self.PATHS.values():
            assert path in listed, path

    def test_a_project_choosing_only_claude_code_gets_no_other_tool_file(self, tmp_path: Path) -> None:
        files = self._render(tmp_path, self._config(["claude-code"]))
        assert ".claude/rules/index.md" in files
        for path in ("GEMINI.md", "AGENTS.md", ".cursor/rules/index.mdc"):
            assert path not in files, path

    def test_a_typescript_project_has_typescript_rules_and_no_python_rule(self, tmp_path: Path) -> None:
        files = self._render(tmp_path, self._config(["claude-code", "codex", "gemini", "cursor"], "typescript"))
        for path in self.PATHS.values():
            text = files[path][1].decode("utf-8")
            assert "- **typescript:" in text
            assert "- **python:" not in text

    @pytest.mark.parametrize("tool", ["claude-code", "gemini"])
    def test_the_global_scope_files_hold_no_rules_block(self, tmp_path: Path, tool: str) -> None:
        config = self._config([tool], scope="global")
        files = self._render(tmp_path, config, AiToolScope.GLOBAL)
        for _, data in files.values():
            assert self.START not in data.decode("utf-8")

    def test_rendering_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        config = self._config(["claude-code", "codex", "gemini", "cursor"])
        assert self._render(tmp_path, config) == self._render(tmp_path, config)

    def test_an_override_for_agents_md_still_wins(self, tmp_path: Path) -> None:
        overrides = self._root(tmp_path) / OverrideFolder.DEFAULT_FOLDER
        overrides.mkdir(parents=True)
        (overrides / "AGENTS.md").write_bytes(b"mine\n")
        files = self._render(tmp_path, self._config(["claude-code", "codex", "gemini", "cursor"]))
        managed, data = files["AGENTS.md"]
        assert data == b"mine\n"
        assert managed.override == f"{OverrideFolder.DEFAULT_FOLDER}/AGENTS.md"
