from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.module.rule.budget.budget import RuleBudget
from tests.module.rule.budget.helpers import INDEX, project, write_bytes


class TestFiles:
    def files(self, root: Path) -> List[str]:
        flow = RuleBudget(root)
        config = flow.harness()
        return flow.session_files(config, flow.settings(config))

    def manifest(self, root: Path, entries: List[Tuple[str, str, bool]]) -> None:
        """Write the project manifest, one entry per path, kind and whether the team owns it."""
        files = [
            {
                "path": path,
                "tool": "team" if team else "claude-code",
                "kind": kind,
                "template": "none" if team else f"{kind}/{path}.j2",
                "hash": "sha256:" + "0" * 64,
                **({"owner": "team"} if team else {}),
            }
            for path, kind, team in entries
        ]
        data = {"manifest-version": 1, "engine-version": "1.0.0", "scope": "project", "root": ".", "files": files}
        location = root / ".hscaffold" / "manifest.json"
        location.parent.mkdir(parents=True, exist_ok=True)
        location.write_text(json.dumps(data), encoding="utf-8")

    def test_the_index_comes_first_when_it_exists(self, tmp_path: Path) -> None:
        project(tmp_path)
        write_bytes(tmp_path / INDEX, 10)
        assert self.files(tmp_path)[0] == INDEX

    def test_claude_code_lists_its_instructions_and_its_rule_index(self, tmp_path: Path) -> None:
        project(tmp_path)
        write_bytes(tmp_path / INDEX, 10)
        assert self.files(tmp_path) == [INDEX, "CLAUDE.md", ".claude/rules/index.md"]

    def test_a_tool_that_is_not_chosen_adds_nothing(self, tmp_path: Path) -> None:
        project(tmp_path, ["claude-code"])
        listed = self.files(tmp_path)
        assert "AGENTS.md" not in listed
        assert "GEMINI.md" not in listed
        assert not any(path.startswith(".cursor/") for path in listed)

    def test_codex_with_cursor_lists_agents_md_once(self, tmp_path: Path) -> None:
        project(tmp_path, ["codex", "cursor"])
        listed = self.files(tmp_path)
        assert listed.count("AGENTS.md") == 1
        assert len(listed) == len(set(listed))

    def test_cursor_lists_its_rule_index(self, tmp_path: Path) -> None:
        project(tmp_path, ["cursor"])
        assert ".cursor/rules/index.mdc" in self.files(tmp_path)

    def test_a_tool_at_the_global_scope_adds_nothing(self, tmp_path: Path) -> None:
        project(tmp_path, ["claude-code"], scope="global")
        assert self.files(tmp_path) == []

    @pytest.mark.parametrize("tools", [["claude-code"], ["codex"], ["cursor"], ["gemini"], ["claude-code", "codex"]])
    def test_no_agent_skill_hook_or_permissions_file_is_listed(self, tmp_path: Path, tools: List[str]) -> None:
        project(tmp_path, tools)
        for path in self.files(tmp_path):
            assert "/agents/" not in path
            assert "/skills/" not in path
            assert "hooks" not in path
            assert "settings.json" not in path
            assert "mcp.json" not in path
            assert "config.toml" not in path

    def test_a_rule_page_is_never_listed(self, tmp_path: Path) -> None:
        project(tmp_path)
        write_bytes(tmp_path / INDEX, 10)
        write_bytes(tmp_path / ".harness/rules/pages/RULE-1.md", 10)
        assert ".harness/rules/pages/RULE-1.md" not in self.files(tmp_path)

    def test_an_absent_index_is_not_listed(self, tmp_path: Path) -> None:
        project(tmp_path)
        assert INDEX not in self.files(tmp_path)

    def test_team_owned_rules_and_instructions_follow_the_files_of_the_tools(self, tmp_path: Path) -> None:
        project(tmp_path)
        self.manifest(
            tmp_path,
            [(".claude/rules/team.md", "rule", True), ("docs/TEAM.md", "instructions", True)],
        )
        assert self.files(tmp_path) == [
            "CLAUDE.md",
            ".claude/rules/index.md",
            ".claude/rules/team.md",
            "docs/TEAM.md",
        ]

    def test_a_team_owned_file_already_listed_by_a_tool_is_listed_once(self, tmp_path: Path) -> None:
        project(tmp_path)
        self.manifest(tmp_path, [(".claude/rules/team.md", "rule", True), ("CLAUDE.md", "instructions", True)])
        assert self.files(tmp_path) == ["CLAUDE.md", ".claude/rules/index.md", ".claude/rules/team.md"]

    @pytest.mark.parametrize("kind", ["agent", "ci", "command", "hook", "permissions", "skeleton", "skill"])
    def test_a_team_owned_file_of_another_kind_is_not_listed(self, tmp_path: Path, kind: str) -> None:
        project(tmp_path)
        self.manifest(tmp_path, [(".claude/rules/team.md", "rule", True), (f".claude/other/{kind}.md", kind, True)])
        assert self.files(tmp_path) == ["CLAUDE.md", ".claude/rules/index.md", ".claude/rules/team.md"]

    def test_a_rule_of_the_engine_in_the_manifest_adds_nothing(self, tmp_path: Path) -> None:
        project(tmp_path)
        self.manifest(tmp_path, [(".claude/rules/engine.md", "rule", False), (".claude/rules/team.md", "rule", True)])
        assert self.files(tmp_path) == ["CLAUDE.md", ".claude/rules/index.md", ".claude/rules/team.md"]
