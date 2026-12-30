from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.skill.pack.pack import SkillPackFile


class TestAgentSkills:
    FOLDER: ClassVar[Path] = AppConfigFile().templates("adapter", "ai", "common")
    SKILLS: ClassVar[List[str]] = SkillPackFile().names()
    FILES: ClassVar[List[Path]] = [FOLDER / "AGENTS.md"] + [SkillPackFile().path(name) for name in SKILLS]
    PROPOSING_SKILL: ClassVar[str] = "rule-add"
    PRODUCTS: ClassVar[List[str]] = ["claude", "codex", "gemini", "cursor", "antigravity", "grok"]
    COMMANDS: ClassVar[Dict[str, str]] = {
        "interview": "hscaffold interview",
        "ticket-plan": "hscaffold ticket plan",
        "ticket-run": "hscaffold ticket run",
    }
    GIT_ACTIONS: ClassVar[List[str]] = ["commit", "merge", "rebase", "stash", "reset", "push"]

    def _text(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def _skill(self, name: str) -> str:
        return self._text(SkillPackFile().path(name))

    def _instructions(self) -> str:
        return self._text(self.FOLDER / "AGENTS.md")

    def _front_matter(self, name: str) -> Dict[str, JsonValue]:
        text = self._skill(name)
        match = re.match(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", text, re.DOTALL)
        assert match, f"{name} has no front matter."
        loaded = yaml.safe_load(match.group(1))
        assert isinstance(loaded, dict)
        return loaded

    def test_the_folder_holds_only_the_instructions_as_the_skills_are_held_once_in_the_pack(self) -> None:
        found = [path.relative_to(self.FOLDER).as_posix() for path in self.FOLDER.rglob("*") if path.is_file()]

        assert found == ["AGENTS.md"]

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_front_matter_holds_its_folder_name_a_description_and_at_most_side_effects(self, name: str) -> None:
        data = self._front_matter(name)

        assert sorted(set(data) - {"side-effects"}) == ["description", "name"]
        assert data.get("side-effects", True) is True
        assert data["name"] == name
        assert isinstance(data["description"], str)
        assert data["description"].strip()

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_names_a_hscaffold_command_in_backticks(self, name: str) -> None:
        text = self._skill(name)

        assert re.search(r"`hscaffold[ `]", text)

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_holds_no_script_in_a_fenced_block(self, name: str) -> None:
        text = self._skill(name)
        blocks = re.findall(r"```[^\n]*\n(.*?)```", text, re.DOTALL)

        for block in blocks:
            assert "#!" not in block
            assert "import " not in block
            assert "def " not in block

    @pytest.mark.parametrize("name", sorted(COMMANDS))
    def test_a_skill_holds_the_command_the_interface_names(self, name: str) -> None:
        assert self.COMMANDS[name] in self._skill(name)

    @pytest.mark.parametrize("name", sorted(set(SKILLS) - {PROPOSING_SKILL}))
    def test_a_skill_never_tells_the_agent_to_pass_yes(self, name: str) -> None:
        assert "--yes" not in self._skill(name)

    def test_the_skill_that_proposes_a_rule_leaves_yes_to_the_person(self) -> None:
        assert "never pass --yes" in self._skill(self.PROPOSING_SKILL)

    @pytest.mark.parametrize("path", FILES, ids=lambda path: f"{path.parent.name}/{path.name}")
    def test_no_file_names_a_product(self, path: Path) -> None:
        text = self._text(path).lower()

        assert [word for word in self.PRODUCTS if word in text] == []

    @pytest.mark.parametrize("needle", ["{{ project.name }}", ".agents/skills/", "hscaffold"])
    def test_the_instructions_name_the_project_the_skills_folder_and_the_command(self, needle: str) -> None:
        assert needle in self._instructions()

    @pytest.mark.parametrize("action", GIT_ACTIONS)
    def test_the_instructions_keep_each_git_action_for_a_person(self, action: str) -> None:
        assert action in self._instructions().lower()

    def test_the_instructions_ask_to_run_the_format_and_check_commands(self) -> None:
        text = self._instructions().lower()

        assert "format" in text
        assert "check" in text

    def test_the_instructions_hold_no_rules_marker(self) -> None:
        assert "hscaffold:rules:start" not in self._instructions()
