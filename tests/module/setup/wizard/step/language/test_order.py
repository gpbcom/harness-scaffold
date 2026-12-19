from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, ClassVar, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.language.language import LanguageStep
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.tty import TtyProbe

Consoles = Callable[[str], Tuple[TerminalConsole, TtyProbe]]


class TestLanguageOrder:
    DECLARED: ClassVar[str] = "tests.module.setup.wizard.step.language.fake.declared_command_pack:DeclaredCommandPack"
    MULTI: ClassVar[str] = "tests.module.setup.wizard.step.language.fake.multi_toolchain_pack:MultiToolchainPack"
    SINGLE: ClassVar[str] = "tests.module.setup.wizard.step.language.fake.single_toolchain_pack:SingleToolchainPack"

    @pytest.fixture
    def with_declared(self, site: Path) -> Registry:
        group = RegistryKind.LANGUAGE_PACK.group
        ThrowAwayPackage(site, "fake-packs").declare(group, "declared", self.DECLARED).declare(
            group, "multi", self.MULTI
        ).declare(group, "solo", self.SINGLE).install()
        return Registry(paths=[str(site)])

    def _listing(self, text: str) -> Tuple[int, int, int]:
        positions = [
            re.search(pattern, text) for pattern in (r"Multi\s+alpha", r"Solo\s+solo-pm", r"Declared\s+declared-tool")
        ]
        assert all(positions)
        multi, solo, declared = (found.start() for found in positions if found)
        return multi, solo, declared

    def test_a_pack_that_takes_commands_is_listed_after_the_others(
        self, with_declared: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("\n\n")
        LanguageStep(console, with_declared, environment={"PATH": ""}).answer(WizardAnswers())
        multi, solo, declared = self._listing(probe.output.getvalue())
        assert multi < solo < declared

    def test_the_registry_order_is_kept_by_packs(self, with_declared: Registry, console_for: Consoles) -> None:
        console, _ = console_for("")
        step = LanguageStep(console, with_declared, environment={"PATH": ""})
        assert [pack.describe().id for pack in step.packs()] == ["declared", "multi", "solo"]
        assert [pack.describe().id for pack in step.packs()] == with_declared.names(RegistryKind.LANGUAGE_PACK)

    def test_that_pack_is_never_the_default_which_stays_the_first_of_the_others(
        self, with_declared: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("\n\n")
        answers = LanguageStep(console, with_declared, environment={"PATH": ""}).answer(WizardAnswers())
        assert answers.languages == [LanguageChoice(id="multi")]
        assert re.search(r"1\. \[x\] \s*Multi", probe.output.getvalue())

    def test_that_pack_is_the_last_number_of_the_question(self, with_declared: Registry, console_for: Consoles) -> None:
        console, _ = console_for("3\n")
        answers = LanguageStep(console, with_declared, environment={"PATH": ""}).answer(WizardAnswers())
        assert answers.languages == [LanguageChoice(id="declared")]
