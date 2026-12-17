from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.exception import (
    SESetupInterviewAnswerInvalidError,
    SESetupNoPackError,
    SESetupToolchainUnknownError,
)
from hscaffold.module.setup.wizard.step.language.language import LanguageStep
from hscaffold.module.setup.wizard.step.step import WizardStep
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.tty import TtyProbe

Consoles = Callable[[str], Tuple[TerminalConsole, TtyProbe]]


class TestLanguageStep:
    def test_the_step_is_the_second_of_five(self) -> None:
        assert issubclass(LanguageStep, WizardStep)
        assert (LanguageStep.NUMBER, LanguageStep.TITLE, LanguageStep.KEY) == (2, "Languages", "languages")

    def test_the_loading_line_is_written_first(self, registry: Registry, console_for: Consoles) -> None:
        console, probe = console_for("\n\n")
        LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert LanguageStep.LOADING_LINE == "Reading the installed packs and adapters..."
        assert LanguageStep.LOADING_LINE in probe.output.getvalue()

    def test_both_packs_are_listed_with_the_tools_of_their_default_toolchain(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("\n\n")
        LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        text = probe.output.getvalue()
        assert re.search(r"Multi\s+alpha", text)
        assert re.search(r"Solo\s+solo-pm", text)

    def test_the_packs_are_the_registry_names_loaded_one_by_one(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, _ = console_for("")
        step = LanguageStep(console, registry, environment={"PATH": ""})
        assert [pack.describe().id for pack in step.packs()] == registry.names(RegistryKind.LANGUAGE_PACK)

    def test_the_first_pack_is_the_default_and_marked(self, registry: Registry, console_for: Consoles) -> None:
        console, probe = console_for("\n\n")
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert answers.languages == [LanguageChoice(id="multi")]
        assert re.search(r"1\. \[x\] ", probe.output.getvalue())

    def test_the_toolchain_npm_is_held_with_its_name(self, registry: Registry, console_for: Consoles) -> None:
        console, _ = console_for("1\nnpm\n")
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert answers.languages == [LanguageChoice(id="multi", toolchain="npm")]
        assert answers.languages[0].entry() == {"id": "multi", "toolchain": "npm"}

    def test_a_pack_with_one_toolchain_gets_no_question_and_its_entry_is_its_id(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("2\n")
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert answers.languages == [LanguageChoice(id="solo")]
        assert answers.languages[0].entry() == "solo"
        assert "Which toolchain" not in probe.output.getvalue()

    def test_two_packs_are_asked_in_order(self, registry: Registry, console_for: Consoles) -> None:
        console, _ = console_for("1,2\njest\n")
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert answers.languages == [LanguageChoice(id="multi", toolchain="jest"), LanguageChoice(id="solo")]

    def test_a_typed_yarn_is_refused_with_the_declared_names_and_asked_again(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("1\nyarn\nnpm\n")
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        text = probe.output.getvalue()
        assert "default, npm, jest" in text
        assert answers.languages == [LanguageChoice(id="multi", toolchain="npm")]

    def test_an_empty_registry_raises_the_no_pack_error(self, empty_registry: Registry, console_for: Consoles) -> None:
        console, _ = console_for("")
        with pytest.raises(SESetupNoPackError):
            LanguageStep(console, empty_registry, environment={"PATH": ""}).answer(WizardAnswers())

    def test_a_pack_that_cannot_be_loaded_is_named_in_a_warning_and_left_out(
        self, site: Path, console_for: Consoles
    ) -> None:
        group = RegistryKind.LANGUAGE_PACK.group
        ThrowAwayPackage(site, "broken-pack").declare(group, "broken", "no_such_module_anywhere:Pack").install()
        registry = Registry(scanner=EntryPointScanner(paths=[str(site)]))
        console, probe = console_for("")
        step = LanguageStep(console, registry, environment={"PATH": ""})
        assert step.packs() == []
        assert "broken" in probe.output.getvalue()

    def test_a_missing_tool_gives_a_warning_naming_it_and_the_step_continues(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("1\n\n")
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert "alpha was not found, needed by the Multi pack." in probe.output.getvalue()
        assert answers.languages == [LanguageChoice(id="multi")]

    def test_a_tool_on_the_path_gives_no_warning(
        self, registry: Registry, console_for: Consoles, tool_folder: str
    ) -> None:
        console, probe = console_for("1\nnpm\n")
        LanguageStep(console, registry, environment={"PATH": tool_folder}).answer(WizardAnswers())
        assert "was not found" not in probe.output.getvalue()

    def test_only_the_tools_of_the_chosen_toolchain_are_checked(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("1\nnpm\n")
        LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        text = probe.output.getvalue()
        assert "npm was not found, needed by the Multi pack." in text
        assert "npx was not found, needed by the Multi pack." in text
        assert "alpha was not found" not in text

    def test_the_step_ends_with_its_line_naming_the_non_default_toolchain(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("1,2\nnpm\n")
        LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert "Step 2 of 5 Languages: Multi (npm), Solo" in probe.output.getvalue()

    def test_an_answer_of_the_interview_is_shown_with_its_mark_and_kept(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, probe = console_for("y\n")
        given = WizardAnswers(languages=[LanguageChoice(id="multi", toolchain="npm")], from_interview=["languages"])
        answers = LanguageStep(console, registry, environment={"PATH": ""}).answer(given)
        text = probe.output.getvalue()
        assert WizardStep.FROM_INTERVIEW in text
        assert "Keep it?" in text
        assert answers.languages == [LanguageChoice(id="multi", toolchain="npm")]

    def test_an_interview_entry_naming_an_undeclared_toolchain_is_refused(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, _ = console_for("y\n")
        given = WizardAnswers(languages=[LanguageChoice(id="multi", toolchain="yarn")], from_interview=["languages"])
        with pytest.raises(SESetupToolchainUnknownError) as refusal:
            LanguageStep(console, registry, environment={"PATH": ""}).answer(given)
        assert "yarn" in str(refusal.value)
        assert refusal.value.exit_code == ExitCode.USAGE

    def test_an_interview_entry_naming_a_pack_that_is_not_installed_is_refused(
        self, registry: Registry, console_for: Consoles
    ) -> None:
        console, _ = console_for("y\n")
        given = WizardAnswers(languages=[LanguageChoice(id="ghost")], from_interview=["languages"])
        with pytest.raises(SESetupInterviewAnswerInvalidError) as refusal:
            LanguageStep(console, registry, environment={"PATH": ""}).answer(given)
        assert refusal.value.exit_code == ExitCode.USAGE

    def test_no_colour_code_is_written_under_no_color(self, registry: Registry, console_for: Consoles) -> None:
        console, probe = console_for("1\nnpm\n")
        LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert "\x1b[" not in probe.output.getvalue()

    def test_no_file_is_written(
        self, registry: Registry, console_for: Consoles, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        work = tmp_path / "work"
        work.mkdir()
        monkeypatch.chdir(work)
        console, _ = console_for("1,2\nnpm\n")
        LanguageStep(console, registry, environment={"PATH": ""}).answer(WizardAnswers())
        assert list(work.iterdir()) == []
