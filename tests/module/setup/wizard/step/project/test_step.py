from __future__ import annotations

from pathlib import Path
from typing import Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.project.project import ProjectStep
from tests.module.lifecycle.tty import TtyProbe


class TestProjectStep:
    def section(self, answers: WizardAnswers) -> ProjectConfig:
        assert answers.project is not None
        return answers.project

    def a_step(self, answers: str, folder: Path) -> Tuple[ProjectStep, TtyProbe]:
        probe = TtyProbe(answers=answers)
        return ProjectStep(TerminalConsole(probe=probe), folder), probe

    def test_the_step_is_numbered_and_keyed(self) -> None:
        assert (ProjectStep.NUMBER, ProjectStep.TITLE, ProjectStep.KEY) == (1, "Project", "project")

    def test_the_name_defaults_to_the_folder_name(self, tmp_path: Path) -> None:
        step, _ = self.a_step("\n\n", tmp_path / "acme-api")
        result = step.answer(WizardAnswers())
        assert result.project == ProjectConfig(name="acme-api")
        assert self.section(result).description is None

    def test_a_typed_name_and_description_are_kept_and_shown(self, tmp_path: Path) -> None:
        step, probe = self.a_step("  Billing  \nBilling API for Acme\n", tmp_path / "acme-api")
        result = step.answer(WizardAnswers())
        assert result.project == ProjectConfig(name="Billing", description="Billing API for Acme")
        assert "Step 1 of 5 Project: Billing - Billing API for Acme" in probe.output.getvalue()

    def test_a_name_of_100_characters_is_accepted(self, tmp_path: Path) -> None:
        step, _ = self.a_step("a" * 100 + "\n\n", tmp_path)
        assert self.section(step.answer(WizardAnswers())).name == "a" * 100

    def test_a_name_of_101_characters_is_refused_and_asked_again(self, tmp_path: Path) -> None:
        step, probe = self.a_step("a" * 101 + "\nacme\n\n", tmp_path / "folder")
        result = step.answer(WizardAnswers())
        assert self.section(result).name == "acme"
        assert probe.output.getvalue().count("Project name") == 2
        assert "1 to 100 characters" in probe.output.getvalue()

    def test_an_empty_name_is_refused_and_asked_again(self) -> None:
        step, probe = self.a_step("\nacme\n\n", Path("/"))
        result = step.answer(WizardAnswers())
        assert self.section(result).name == "acme"
        assert probe.output.getvalue().count("Project name") == 2

    def test_a_description_of_201_characters_is_refused_and_asked_again(self, tmp_path: Path) -> None:
        step, probe = self.a_step("acme\n" + "d" * 201 + "\nshort\n", tmp_path)
        result = step.answer(WizardAnswers())
        assert result.project == ProjectConfig(name="acme", description="short")
        assert probe.output.getvalue().count("One-line description") == 2

    def test_an_empty_description_gives_none(self, tmp_path: Path) -> None:
        step, _ = self.a_step("acme\n\n", tmp_path)
        assert self.section(step.answer(WizardAnswers())).description is None

    def test_a_project_kept_from_the_interview_is_not_asked(self, tmp_path: Path) -> None:
        answers = WizardAnswers(project=ProjectConfig(name="kept"), from_interview=["project"])
        step, probe = self.a_step("y\n", tmp_path)
        result = step.answer(answers)
        assert self.section(result).name == "kept"
        assert "Project name" not in probe.output.getvalue()
        assert "[from the interview]" in probe.output.getvalue()

    def test_no_file_is_written(self, tmp_path: Path) -> None:
        folder = tmp_path / "work"
        folder.mkdir()
        step, _ = self.a_step("acme\nA project\n", folder)
        step.answer(WizardAnswers())
        assert sorted(tmp_path.rglob("*")) == [folder]
