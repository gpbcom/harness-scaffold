from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional, Tuple

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.setup.init.init import InitFlow
from hscaffold.module.setup.init.summary.summary import SummaryFlow
from hscaffold.module.setup.wizard.step.company.company import CompanyStep
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.wizard.step.company.fixed_choice import FixedChoice
from tests.module.setup.wizard.wizard.conftest import BUILT_MODULES, FULL_ANSWERS, CancellingConsole


class TestCompanyQuestion:
    def _wizard(
        self,
        folder: Path,
        pin: Optional[PackPin] = None,
        interrupted: bool = False,
        answers: Optional[List[str]] = None,
        console_type: type = TerminalConsole,
    ) -> Tuple[SetupWizard, CompanyStep, FixedChoice, TtyProbe]:
        script = FULL_ANSWERS if answers is None else answers
        probe = TtyProbe("".join(f"{line}\n" for line in script))
        console = console_type(probe=probe)
        choice = FixedChoice(folder, console, pin=pin, interrupted=interrupted)
        company = CompanyStep(console, folder, choice=choice)
        wizard = SetupWizard(
            folder=folder,
            version="0.1.0",
            registry=Registry(),
            console=console,
            built_modules=BUILT_MODULES,
            company=company,
        )
        return wizard, company, choice, probe

    def test_the_question_comes_after_the_five_numbered_steps(self, folder: Path) -> None:
        wizard, _, choice, probe = self._wizard(folder)
        assert asyncio.run(wizard.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert text.index("Step 5 of 5") < text.index(CompanyStep.TITLE)
        assert choice.asked == 1

    def test_the_numbered_headers_are_unchanged(self, folder: Path) -> None:
        wizard, _, _, probe = self._wizard(folder, FixedChoice.a_pin())
        asyncio.run(wizard.init())
        text = probe.output.getvalue()
        positions = [text.index(f"Step {number} of 5") for number in range(1, 6)]
        assert positions == sorted(positions)
        assert sum(line.startswith("Step ") for line in text.splitlines()) == 6

    def test_the_question_comes_before_the_summary(self, folder: Path) -> None:
        wizard, _, _, probe = self._wizard(folder, FixedChoice.a_pin(), answers=[*FULL_ANSWERS, "n"])
        flow = InitFlow(
            folder=folder, version="0.1.0", registry=Registry([GitHostAdapter.CONTRACT]), console=wizard.console
        )
        flow.wizard = wizard
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert text.index(CompanyStep.TITLE) < text.index(SummaryFlow.QUESTION)

    def test_a_chosen_pin_is_written_to_extends_in_harness_yaml(self, folder: Path) -> None:
        pin = FixedChoice.a_pin()
        wizard, _, _, _ = self._wizard(folder, pin)
        asyncio.run(wizard.init())
        config = wizard.build_config(wizard.answers)
        assert config.extends == f"{pin.source}@{pin.version}"
        assert f"extends: {pin.source}@{pin.version}" in HarnessConfigFile().dump(config)

    def test_a_declined_question_leaves_extends_out_of_harness_yaml(self, folder: Path) -> None:
        wizard, _, _, _ = self._wizard(folder)
        asyncio.run(wizard.init())
        config = wizard.build_config(wizard.answers)
        assert config.extends is None
        assert "extends" not in HarnessConfigFile().dump(config)

    def test_a_setup_cancelled_after_the_pin_was_installed_removes_it_first(self, folder: Path) -> None:
        pin = FixedChoice.a_pin()
        wizard, company, choice, probe = self._wizard(folder, pin, interrupted=True)
        assert asyncio.run(wizard.init()) == ExitCode.CANCELLED
        text = probe.output.getvalue()
        assert choice.undone == [pin]
        assert company.pin is None
        assert text.index(FixedChoice.UNDONE_LINE) < text.index(SetupWizard.CANCELLED_LINE)
        assert list(folder.iterdir()) == []

    def test_a_setup_cancelled_before_the_question_undoes_nothing(self, folder: Path) -> None:
        wizard, _, choice, probe = self._wizard(folder, FixedChoice.a_pin(), console_type=CancellingConsole)
        assert asyncio.run(wizard.init()) == ExitCode.CANCELLED
        assert choice.asked == 0
        assert choice.undone == []
        assert SetupWizard.CANCELLED_LINE in probe.output.getvalue()
