from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile


class TestAgentSkills:
    FOLDER: ClassVar[Path] = AppConfigFile().templates("adapter", "ai", "common")
    SKILLS: ClassVar[List[str]] = ["hscaffold", "board", "interview", "release", "ticket-plan", "ticket-run"]
    FILES: ClassVar[List[str]] = ["AGENTS.md"] + [f"skills/{name}/SKILL.md" for name in SKILLS]
    PRODUCTS: ClassVar[List[str]] = ["claude", "codex", "gemini", "cursor", "antigravity", "grok"]
    COMMANDS: ClassVar[Dict[str, str]] = {
        "interview": "hscaffold interview",
        "ticket-plan": "hscaffold ticket plan",
        "ticket-run": "hscaffold ticket run",
    }
    GIT_ACTIONS: ClassVar[List[str]] = ["commit", "merge", "rebase", "stash", "reset", "push"]

    def _text(self, relative: str) -> str:
        return (self.FOLDER / relative).read_text(encoding="utf-8")

    def _front_matter(self, relative: str) -> Dict[str, str]:
        text = self._text(relative)
        match = re.match(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", text, re.DOTALL)
        assert match, f"{relative} has no front matter."
        loaded = yaml.safe_load(match.group(1))
        assert isinstance(loaded, dict)
        return loaded

    def test_the_folder_holds_exactly_the_seven_files_of_the_interface(self) -> None:
        found = sorted(path.relative_to(self.FOLDER).as_posix() for path in self.FOLDER.rglob("*") if path.is_file())

        assert found == sorted(self.FILES)

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_front_matter_holds_only_its_folder_name_and_a_description(self, name: str) -> None:
        data = self._front_matter(f"skills/{name}/SKILL.md")

        assert sorted(data) == ["description", "name"]
        assert data["name"] == name
        assert isinstance(data["description"], str)
        assert data["description"].strip()

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_names_a_hscaffold_command_in_backticks(self, name: str) -> None:
        text = self._text(f"skills/{name}/SKILL.md")

        assert re.search(r"`hscaffold[ `]", text)

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_holds_no_script_in_a_fenced_block(self, name: str) -> None:
        text = self._text(f"skills/{name}/SKILL.md")
        blocks = re.findall(r"```[^\n]*\n(.*?)```", text, re.DOTALL)

        for block in blocks:
            assert "#!" not in block
            assert "import " not in block
            assert "def " not in block

    @pytest.mark.parametrize("name", sorted(COMMANDS))
    def test_a_skill_holds_the_command_the_interface_names(self, name: str) -> None:
        assert self.COMMANDS[name] in self._text(f"skills/{name}/SKILL.md")

    @pytest.mark.parametrize("name", SKILLS)
    def test_a_skill_never_tells_the_agent_to_pass_yes(self, name: str) -> None:
        assert "--yes" not in self._text(f"skills/{name}/SKILL.md")

    @pytest.mark.parametrize("relative", FILES)
    def test_no_file_names_a_product(self, relative: str) -> None:
        text = self._text(relative).lower()

        assert [word for word in self.PRODUCTS if word in text] == []

    @pytest.mark.parametrize("needle", ["{{ project.name }}", ".agents/skills/", "hscaffold"])
    def test_the_instructions_name_the_project_the_skills_folder_and_the_command(self, needle: str) -> None:
        assert needle in self._text("AGENTS.md")

    @pytest.mark.parametrize("action", GIT_ACTIONS)
    def test_the_instructions_keep_each_git_action_for_a_person(self, action: str) -> None:
        assert action in self._text("AGENTS.md").lower()

    def test_the_instructions_ask_to_run_the_format_and_check_commands(self) -> None:
        text = self._text("AGENTS.md").lower()

        assert "format" in text
        assert "check" in text

    def test_the_instructions_hold_no_rules_marker(self) -> None:
        assert "hscaffold:rules:start" not in self._text("AGENTS.md")
