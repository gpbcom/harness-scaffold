from __future__ import annotations

# Standard library imports
import os
from pathlib import Path
from typing import Optional, Sequence, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project_management.enums import ProjectManagementTool
from hscaffold.models.config.project_management.project_management_config import ProjectManagementConfig
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.modules.module_step import ModuleStep
from hscaffold.terminal.consoles.console import TerminalConsole
from tests.lifecycle.tty import TtyProbe


class TestModuleStep:
    BUILT = ("tickets", "specs", "board", "rules", "qa")

    def build(self, answers: str, built: Optional[Sequence[str]] = BUILT) -> Tuple[ModuleStep, TtyProbe]:
        probe = TtyProbe(answers)
        return ModuleStep(TerminalConsole(probe=probe), built_modules=built), probe

    def test_the_step_is_the_fifth_of_five(self) -> None:
        assert (ModuleStep.NUMBER, ModuleStep.TITLE, ModuleStep.KEY) == (5, "Modules", "modules")

    def test_the_engine_has_built_no_module_in_this_phase(self) -> None:
        assert ModuleStep.BUILT_MODULES == ()

    def test_the_defaults_switch_on_tickets_specs_board_and_rules_and_leave_qa_off(self) -> None:
        step, _ = self.build("\n")
        result = step.answer(WizardAnswers())
        assert result.modules == ModulesConfig(tickets=True, specs=True, board=True, rules=True, qa=False)

    def test_every_module_is_listed_with_its_help(self) -> None:
        step, probe = self.build("\n")
        step.answer(WizardAnswers())
        output = probe.output.getvalue()
        for name, help_text in ModuleStep.MODULE_HELP.items():
            assert name in output
            assert help_text in output

    def test_a_built_module_is_not_marked_as_unavailable(self) -> None:
        step, probe = self.build("\n")
        step.answer(WizardAnswers())
        assert ModuleStep.NOT_BUILT not in probe.output.getvalue()

    def test_with_no_module_built_all_are_marked_unavailable_and_held_false(self) -> None:
        probe = TtyProbe("\n")
        step = ModuleStep(TerminalConsole(probe=probe))
        result = step.answer(WizardAnswers())
        assert probe.output.getvalue().count("(not available yet)") == 5
        assert result.modules == ModulesConfig(tickets=False, specs=False, board=False, rules=False, qa=False)

    def test_a_module_not_built_stays_false_beside_one_that_is(self) -> None:
        step, probe = self.build("\n", built=("tickets", "rules"))
        result = step.answer(WizardAnswers())
        assert probe.output.getvalue().count("(not available yet)") == 3
        assert result.modules == ModulesConfig(tickets=True, specs=False, board=False, rules=True, qa=False)

    def test_choosing_qa_alone_switches_only_qa_on(self) -> None:
        step, _ = self.build("5\n")
        result = step.answer(WizardAnswers())
        assert result.modules == ModulesConfig(tickets=False, specs=False, board=False, rules=False, qa=True)

    @pytest.mark.parametrize(
        ("picked", "expected"),
        [
            ("3", ModulesConfig(tickets=True, specs=False, board=True, rules=True, qa=False)),
            ("1", ModulesConfig(tickets=True, specs=False, board=False, rules=True, qa=False)),
        ],
    )
    def test_a_chosen_module_switches_on_the_one_it_needs(self, picked: str, expected: ModulesConfig) -> None:
        step, _ = self.build(f"{picked}\n")
        result = step.answer(WizardAnswers())
        assert result.modules == expected

    def test_a_dependency_switched_on_is_reported(self) -> None:
        with_dependency, probe = self.build("3\n")
        with_dependency.answer(WizardAnswers())
        without_dependency, baseline = self.build("5\n")
        without_dependency.answer(WizardAnswers())
        assert probe.output.getvalue().count("tickets") > baseline.output.getvalue().count("tickets")

    def test_a_module_whose_dependency_is_not_built_is_switched_off(self) -> None:
        step, _ = self.build("1\n", built=("board",))
        result = step.answer(WizardAnswers())
        assert result.modules == ModulesConfig(tickets=False, specs=False, board=False, rules=False, qa=False)

    def test_the_board_with_no_project_management_tool_keeps_its_state_in_the_repository(self) -> None:
        answers = WizardAnswers(project_management=ProjectManagementConfig(tool=ProjectManagementTool.NONE))
        step, probe = self.build("\n")
        step.answer(answers)
        assert "repository" in probe.output.getvalue().lower()

    def test_the_board_with_a_project_management_tool_says_nothing_of_the_repository(self) -> None:
        answers = WizardAnswers(project_management=ProjectManagementConfig(tool=ProjectManagementTool.JIRA))
        step, probe = self.build("\n")
        step.answer(answers)
        assert "repository" not in probe.output.getvalue().lower()

    def test_the_step_ends_with_the_modules_switched_on(self) -> None:
        step, probe = self.build("5\n")
        step.answer(WizardAnswers())
        assert "Step 5 of 5 Modules: qa" in probe.output.getvalue()

    def test_a_step_with_nothing_switched_on_shows_none(self) -> None:
        probe = TtyProbe("\n")
        ModuleStep(TerminalConsole(probe=probe)).answer(WizardAnswers())
        assert "Step 5 of 5 Modules: none" in probe.output.getvalue()

    def test_modules_kept_from_the_interview_are_not_asked(self) -> None:
        kept = ModulesConfig(tickets=True, specs=False, board=False, rules=True, qa=False)
        step, probe = self.build("y\n")
        result = step.answer(WizardAnswers(modules=kept, from_interview=["modules"]))
        output = probe.output.getvalue()
        assert result.modules == kept
        assert ModuleStep.FROM_INTERVIEW in output
        assert "numbers separated by commas" not in output

    def test_no_file_is_written(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        step, _ = self.build("3\n")
        step.answer(WizardAnswers())
        assert os.listdir(tmp_path) == []
