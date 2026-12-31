from __future__ import annotations

# Standard library imports
from typing import Callable, ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.contract.ai.skill.run.line import SkillLine


class TestConfirmation:
    PARAGRAPH: ClassVar[str] = (
        "When the command asks for a confirmation, ask the person in the chat and wait for their answer. "
        "Do nothing more without it, and never answer for them."
    )
    CONFIRMS: ClassVar[Dict[str, bool]] = {
        "tickets-open": False,
        "tickets-plan": True,
        "tickets-approve": True,
        "tickets-run": True,
        "board-show": False,
        "board-create": False,
        "board-publish": False,
        "board-branches": False,
        "board-prune": False,
        "board-release": True,
        "board-watch": False,
        "board-babysit": True,
        "board-schedule": True,
        "claim-take": False,
        "claim-handover": False,
        "claim-release": False,
        "claim-idle": False,
    }

    def test_the_packaged_catalogue_marks_the_commands_that_confirm(
        self, catalogue: Dict[str, Tuple[List[str], bool]]
    ) -> None:
        assert {name: confirms for name, (_, confirms) in catalogue.items()} == self.CONFIRMS

    @pytest.mark.parametrize(("name", "confirms"), CONFIRMS.items())
    def test_only_the_skill_of_a_command_that_confirms_asks_the_person_in_the_chat(
        self, name: str, confirms: bool, rendered_skill: Callable[[str], str]
    ) -> None:
        assert (self.PARAGRAPH in rendered_skill(name).splitlines()) is confirms

    @pytest.mark.parametrize("name", CONFIRMS)
    def test_no_shell_line_of_a_skill_answers_for_the_person(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        lines = SkillLine(rendered_skill(name)).shell_lines()

        assert lines
        assert [line for line in lines if "--yes" in line] == []

    @pytest.mark.parametrize("name", CONFIRMS)
    def test_the_front_matter_of_a_skill_keeps_the_name_of_its_command(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        lines = rendered_skill(name).splitlines()

        assert lines[0] == "---"
        assert f"name: {name}" in lines[1 : lines.index("---", 1)]
