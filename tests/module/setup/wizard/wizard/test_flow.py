from __future__ import annotations

import asyncio

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from tests.module.setup.wizard.wizard.conftest import WizardBuilder


class TestWizardFlow:
    def test_the_welcome_and_the_machine_check_come_before_the_first_question(self, build: WizardBuilder) -> None:
        wizard, probe, _ = build()
        assert asyncio.run(wizard.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert "hscaffold 0.1.0" in text
        assert "Harness-Scaffold project setup" in text
        assert text.index("Machine check") < text.index("Project name")
        assert text.index("Project name") < text.index("Which Git host?")

    def test_the_steps_run_in_order_and_say_step_n_of_5(self, build: WizardBuilder) -> None:
        wizard, probe, _ = build()
        asyncio.run(wizard.init())
        text = probe.output.getvalue()
        positions = [text.index(f"Step {number} of 5") for number in range(1, 6)]
        assert positions == sorted(positions)

    def test_the_answers_are_held_in_memory(self, build: WizardBuilder) -> None:
        wizard, _, folder = build()
        asyncio.run(wizard.init())
        assert wizard.answers.project is not None
        assert wizard.answers.project.name == folder.name
        assert wizard.answers.git is not None
        assert wizard.answers.modules is not None

    def test_the_npm_answer_gives_the_typescript_pack_with_its_toolchain(self, build: WizardBuilder) -> None:
        wizard, _, _ = build()
        asyncio.run(wizard.init())
        assert wizard.answers.languages == [LanguageChoice(id="typescript", toolchain="npm")]

    def test_the_answers_are_empty_before_init_runs(self, build: WizardBuilder) -> None:
        wizard, _, _ = build()
        assert wizard.answers.languages == []
        assert wizard.answers.project is None

    def test_no_file_is_written(self, build: WizardBuilder) -> None:
        wizard, _, folder = build()
        asyncio.run(wizard.init())
        assert list(folder.iterdir()) == []
