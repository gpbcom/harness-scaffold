from __future__ import annotations

# Standard library imports
import tomllib
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender

NEUTRAL_LINE = "Read the accounting page before you plan."
TOOL_LINE = "Only Claude Code reads this line."
CLAUDE_PLANNER = ".claude/agents/planner.md"
CODEX_PLANNER = ".codex/agents/planner.toml"
SKILL_COPIES = (".claude/skills/ticket-plan/SKILL.md", ".agents/skills/ticket-plan/SKILL.md")
OTHER_COPIES = (".claude/skills/board/SKILL.md", ".agents/skills/board/SKILL.md")


class TestNeutralOverrideRendering:
    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}, {"id": "codex", "scope": "project"}],
            }
        )

    def _override(self, root: Path, target: str, line: str, extend: bool) -> None:
        path = root / OverrideFolder.DEFAULT_FOLDER / target
        path.parent.mkdir(parents=True, exist_ok=True)
        header = f"{OverrideFolder(root).header(target)}\n" if extend else ""
        path.write_bytes(f"{header}{line}\n".encode())

    def _render(self, root: Path) -> Tuple[Dict[str, str], List[str]]:
        files, report = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        return {managed.path: data.decode("utf-8") for managed, data in files}, report.orphans

    def _instructions(self, texts: Dict[str, str]) -> str:
        return str(tomllib.loads(texts[CODEX_PLANNER])["developer_instructions"])

    @pytest.mark.parametrize("extend", [False, True], ids=["replace", "extend"])
    def test_one_override_of_the_neutral_planner_reaches_the_files_of_claude_code_and_codex(
        self, tmp_path: Path, extend: bool
    ) -> None:
        self._override(tmp_path, "agent/planner.md", NEUTRAL_LINE, extend)
        texts, orphans = self._render(tmp_path)
        assert NEUTRAL_LINE in texts[CLAUDE_PLANNER]
        assert NEUTRAL_LINE in self._instructions(texts)
        assert texts[CLAUDE_PLANNER].startswith("---\n")
        assert "hscaffold-override" not in texts[CLAUDE_PLANNER] + texts[CODEX_PLANNER]
        assert orphans == []

    def test_an_override_of_the_neutral_planner_changes_no_other_agent(self, tmp_path: Path) -> None:
        plain_root = tmp_path / "plain"
        changed_root = tmp_path / "changed"
        plain_root.mkdir()
        changed_root.mkdir()
        self._override(changed_root, "agent/planner.md", NEUTRAL_LINE, True)
        plain, _ = self._render(plain_root)
        changed, _ = self._render(changed_root)
        assert sorted(path for path in plain if plain[path] != changed[path]) == [CLAUDE_PLANNER, CODEX_PLANNER]

    def test_an_override_of_a_neutral_skill_reaches_the_copy_of_every_tool(self, tmp_path: Path) -> None:
        self._override(tmp_path, "skill/ticket-plan/SKILL.md", NEUTRAL_LINE, True)
        texts, orphans = self._render(tmp_path)
        for path in SKILL_COPIES:
            assert NEUTRAL_LINE in texts[path], path
        for path in OTHER_COPIES:
            assert NEUTRAL_LINE not in texts[path], path
        assert orphans == []

    def test_an_override_of_one_tool_s_file_still_applies_after_the_neutral_one_to_that_tool_only(
        self, tmp_path: Path
    ) -> None:
        self._override(tmp_path, "agent/planner.md", NEUTRAL_LINE, True)
        self._override(tmp_path, CLAUDE_PLANNER, TOOL_LINE, True)
        texts, orphans = self._render(tmp_path)
        claude = texts[CLAUDE_PLANNER]
        assert claude.index(NEUTRAL_LINE) < claude.index(TOOL_LINE)
        assert NEUTRAL_LINE in self._instructions(texts)
        assert TOOL_LINE not in texts[CODEX_PLANNER]
        assert orphans == []

    def test_a_replacing_override_of_one_tool_s_file_wins_over_the_neutral_one(self, tmp_path: Path) -> None:
        self._override(tmp_path, "agent/planner.md", NEUTRAL_LINE, False)
        self._override(tmp_path, CLAUDE_PLANNER, TOOL_LINE, False)
        texts, _ = self._render(tmp_path)
        assert texts[CLAUDE_PLANNER] == f"{TOOL_LINE}\n"
        assert NEUTRAL_LINE in self._instructions(texts)
