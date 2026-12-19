from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from tests.module.lifecycle.tty import TtyProbe

QUESTION = "Write these changes?"


def console_for(answers: str = "", interactive: bool = True) -> TerminalConsole:
    return TerminalConsole(probe=TtyProbe(answers=answers, interactive=interactive))


def output_of(console: TerminalConsole) -> str:
    probe = console.probe
    assert isinstance(probe, TtyProbe)
    return probe.output.getvalue()


class TestWriteApproval:
    def test_assume_yes_confirms_at_once_and_asks_nothing(self) -> None:
        console = console_for("", interactive=False)
        answer = WriteApproval(console, assume_yes=True).confirm(QUESTION)
        assert answer == ConfirmAnswer.YES
        assert output_of(console) == ""

    def test_with_no_terminal_and_no_assume_yes_the_answer_is_unattended(self) -> None:
        answer = WriteApproval(console_for("", interactive=False)).confirm(QUESTION)
        assert answer == ConfirmAnswer.UNATTENDED

    @pytest.mark.parametrize(
        ("typed", "expected"),
        [("y\n", ConfirmAnswer.YES), ("yes\n", ConfirmAnswer.YES), ("n\n", ConfirmAnswer.NO), ("\n", ConfirmAnswer.NO)],
    )
    def test_with_a_terminal_the_typed_answer_gives_yes_or_no(self, typed: str, expected: ConfirmAnswer) -> None:
        answer = WriteApproval(console_for(typed)).confirm(QUESTION)
        assert answer == expected

    def test_settling_an_unattended_answer_names_the_yes_option_and_fails(self) -> None:
        console = console_for("", interactive=False)
        code = WriteApproval(console).settle(ConfirmAnswer.UNATTENDED, "upgrade")
        assert code == ExitCode.FAILURE
        assert "hscaffold upgrade --yes" in output_of(console)

    def test_settling_a_declined_answer_prints_nothing_written_and_succeeds(self) -> None:
        console = console_for("")
        code = WriteApproval(console).settle(ConfirmAnswer.NO, "upgrade")
        assert code == ExitCode.SUCCESS
        assert "Nothing written." in output_of(console)

    def test_settling_a_yes_answer_prints_nothing_and_returns_none(self) -> None:
        console = console_for("")
        code: Optional[ExitCode] = WriteApproval(console).settle(ConfirmAnswer.YES, "upgrade")
        assert code is None
        assert output_of(console) == ""
