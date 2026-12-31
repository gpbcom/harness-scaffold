from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.company.company import CompanyStep
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.wizard.step.company.fixed_choice import FixedChoice


class TestCompanyStep:
    def _step(self, folder: Path, pin: Optional[PackPin] = None) -> Tuple[CompanyStep, FixedChoice, TtyProbe]:
        probe = TtyProbe()
        console = TerminalConsole(probe=probe)
        choice = FixedChoice(folder, console, pin=pin)
        return CompanyStep(console, folder, choice=choice), choice, probe

    def test_the_step_has_a_title_and_no_number(self) -> None:
        assert CompanyStep.TITLE == "Shared configuration"
        assert not hasattr(CompanyStep, "NUMBER")

    def test_a_chosen_pin_sets_extends_from_its_source_and_version(self, tmp_path: Path) -> None:
        pin = FixedChoice.a_pin()
        step, choice, probe = self._step(tmp_path, pin)
        answers = asyncio.run(step.choose(WizardAnswers()))
        assert answers.extends == f"{pin.source}@{pin.version}"
        assert step.pin == pin
        assert choice.asked == 1
        assert CompanyStep.TITLE in probe.output.getvalue()
        assert " of 5" not in probe.output.getvalue()

    def test_a_declined_question_leaves_the_answers_unchanged(self, tmp_path: Path) -> None:
        step, choice, _ = self._step(tmp_path)
        answers = asyncio.run(step.choose(WizardAnswers()))
        assert answers == WizardAnswers()
        assert answers.extends is None
        assert step.pin is None
        assert choice.asked == 1

    def test_undo_removes_the_installed_pin_once(self, tmp_path: Path) -> None:
        pin = FixedChoice.a_pin()
        step, choice, _ = self._step(tmp_path, pin)
        asyncio.run(step.choose(WizardAnswers()))
        step.undo()
        step.undo()
        assert choice.undone == [pin]
        assert step.pin is None

    def test_undo_does_nothing_when_no_pin_was_installed(self, tmp_path: Path) -> None:
        step, choice, _ = self._step(tmp_path)
        asyncio.run(step.choose(WizardAnswers()))
        step.undo()
        assert choice.undone == []
