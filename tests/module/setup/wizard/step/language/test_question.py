from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.module.setup.exception import SESetupToolchainUnknownError
from hscaffold.module.setup.wizard.step.language.question import ToolchainQuestion
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.wizard.step.language.fake.multi_toolchain_pack import MultiToolchainPack
from tests.module.setup.wizard.step.language.fake.single_toolchain_pack import SingleToolchainPack


def asked(answers: str) -> Tuple[ToolchainQuestion, TtyProbe]:
    probe = TtyProbe(answers=answers)
    return ToolchainQuestion(TerminalConsole(probe=probe)), probe


class TestToolchainQuestion:
    @pytest.mark.parametrize(
        ("toolchain", "tools"),
        [("default", ["alpha"]), ("npm", ["npm", "npx"]), ("jest", ["npm", "npx", "jest"])],
    )
    def test_the_tools_are_the_distinct_programs_in_order(self, toolchain: str, tools: List[str]) -> None:
        question, _ = asked("")
        assert question.tools(MultiToolchainPack(), toolchain) == tools

    def test_a_declared_toolchain_is_returned_by_validate(self) -> None:
        question, _ = asked("")
        assert question.validate(MultiToolchainPack(), "npm") == "npm"

    def test_an_undeclared_toolchain_is_refused_naming_the_declared_ones(self) -> None:
        question, _ = asked("")
        with pytest.raises(SESetupToolchainUnknownError) as refusal:
            question.validate(MultiToolchainPack(), "yarn")
        message = str(refusal.value)
        for name in ("multi", "yarn", "default", "npm", "jest"):
            assert name in message
        assert refusal.value.exit_code == ExitCode.USAGE

    def test_a_pack_with_one_toolchain_is_not_asked_about(self) -> None:
        question, probe = asked("")
        assert question.choose(SingleToolchainPack()) == LanguageChoice(id="solo")
        assert probe.output.getvalue() == ""

    def test_the_question_lists_each_toolchain_with_its_tools_and_marks_the_default(self) -> None:
        question, probe = asked("\n")
        question.choose(MultiToolchainPack())
        text = probe.output.getvalue()
        assert "Which toolchain should the Multi pack use?" in text
        assert re.search(r"\(o\) default\s+alpha", text)
        assert re.search(r"\( \) npm\s+npm, npx", text)
        assert re.search(r"\( \) jest\s+npm, npx, jest", text)

    def test_an_empty_answer_takes_the_default(self) -> None:
        question, _ = asked("\n")
        choice = question.choose(MultiToolchainPack())
        assert choice == LanguageChoice(id="multi")
        assert choice.entry() == "multi"

    def test_a_typed_default_is_held_as_the_default(self) -> None:
        question, _ = asked("default\n")
        assert question.choose(MultiToolchainPack()) == LanguageChoice(id="multi")

    @pytest.mark.parametrize("name", ["npm", "jest"])
    def test_another_toolchain_is_held_with_its_name(self, name: str) -> None:
        question, _ = asked(f"{name}\n")
        choice = question.choose(MultiToolchainPack())
        assert choice == LanguageChoice(id="multi", toolchain=name)
        assert choice.entry() == {"id": "multi", "toolchain": name}

    def test_a_typed_name_the_pack_does_not_declare_is_refused_and_asked_again(self) -> None:
        question, probe = asked("yarn\nnpm\n")
        choice = question.choose(MultiToolchainPack())
        text = probe.output.getvalue()
        assert "yarn" in text
        assert "default, npm, jest" in text
        assert choice == LanguageChoice(id="multi", toolchain="npm")

    def test_no_colour_code_is_written_under_no_color(self) -> None:
        question, probe = asked("npm\n")
        question.choose(MultiToolchainPack())
        assert "\x1b[" not in probe.output.getvalue()

    def test_no_file_is_written(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        question, _ = asked("npm\n")
        question.choose(MultiToolchainPack())
        assert list(tmp_path.iterdir()) == []
