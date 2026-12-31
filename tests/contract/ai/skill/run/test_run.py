from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.contract.ai.skill.run.line import SkillLine
from tests.contract.ai.skill.run.stand_in_hscaffold import StandInHscaffold


class TestRun:
    COMMANDS: ClassVar[Dict[str, List[str]]] = {
        "tickets-open": ["ticket", "open"],
        "tickets-plan": ["ticket", "plan"],
        "tickets-approve": ["ticket", "approve"],
        "tickets-run": ["ticket", "run"],
        "board-show": ["board"],
        "board-create": ["board", "create"],
        "board-publish": ["board", "publish"],
        "board-branches": ["board", "branches"],
        "board-prune": ["board", "prune"],
        "board-release": ["release"],
        "board-watch": ["board", "watch"],
        "board-babysit": ["board", "babysit"],
        "board-schedule": ["board", "schedule"],
        "claim-take": ["claim", "take"],
        "claim-handover": ["claim", "handover"],
        "claim-release": ["claim", "release"],
        "claim-idle": ["claim", "idle"],
    }
    WITH_ARGUMENTS: ClassVar[List[str]] = [name for name in COMMANDS if name != "board-babysit"]
    REPORT: ClassVar[str] = (
        "Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise."
    )

    def test_the_packaged_catalogue_holds_the_person_commands_with_their_words(
        self, catalogue: Dict[str, Tuple[List[str], bool]]
    ) -> None:
        assert {name: words for name, (words, _) in catalogue.items()} == self.COMMANDS

    @pytest.mark.parametrize("name", WITH_ARGUMENTS)
    def test_the_line_of_a_skill_runs_the_command_with_the_given_arguments(
        self,
        name: str,
        rendered_skill: Callable[[str], str],
        stand_in: StandInHscaffold,
        run_line: Callable[[List[str]], subprocess.CompletedProcess[str]],
    ) -> None:
        stand_in.install(0)

        run_line(SkillLine(rendered_skill(name)).arguments("P2"))

        assert stand_in.record()["arguments"] == [*self.COMMANDS[name], "P2"]

    @pytest.mark.parametrize(
        ("given", "expected"),
        [
            ("", []),
            ("P2", ["P2"]),
            ("T1.01 T1.02", ["T1.01", "T1.02"]),
            ('T1.01 --to "Ada Lovelace"', ["T1.01", "--to", "Ada Lovelace"]),
        ],
        ids=["none", "one", "several", "quoted"],
    )
    def test_the_arguments_are_passed_through_unchanged(
        self,
        given: str,
        expected: List[str],
        rendered_skill: Callable[[str], str],
        stand_in: StandInHscaffold,
        run_line: Callable[[List[str]], subprocess.CompletedProcess[str]],
    ) -> None:
        stand_in.install(0)

        run_line(SkillLine(rendered_skill("tickets-approve")).arguments(given))

        assert stand_in.record()["arguments"] == ["ticket", "approve", *expected]

    @pytest.mark.parametrize("name", WITH_ARGUMENTS)
    def test_the_command_runs_in_the_project_folder(
        self,
        name: str,
        rendered_skill: Callable[[str], str],
        stand_in: StandInHscaffold,
        run_line: Callable[[List[str]], subprocess.CompletedProcess[str]],
        project_folder: Path,
    ) -> None:
        stand_in.install(0)

        run_line(SkillLine(rendered_skill(name)).arguments("P2"))

        assert Path(str(stand_in.record()["folder"])).resolve() == project_folder.resolve()

    @pytest.mark.parametrize("exit_code", [0, 3])
    @pytest.mark.parametrize("name", WITH_ARGUMENTS)
    def test_the_output_and_the_exit_code_are_those_of_the_command(
        self,
        name: str,
        exit_code: int,
        rendered_skill: Callable[[str], str],
        stand_in: StandInHscaffold,
        run_line: Callable[[List[str]], subprocess.CompletedProcess[str]],
    ) -> None:
        stand_in.install(exit_code)

        completed = run_line(SkillLine(rendered_skill(name)).arguments("P2"))

        assert completed.stdout == f"{StandInHscaffold.OUTPUT}\n"
        assert completed.returncode == exit_code

    @pytest.mark.parametrize("name", COMMANDS)
    def test_the_skill_shows_the_output_and_reports_by_the_exit_code(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        assert self.REPORT in rendered_skill(name).splitlines()
