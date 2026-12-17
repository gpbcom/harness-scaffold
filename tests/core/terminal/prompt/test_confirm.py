from __future__ import annotations

import io
from typing import Callable, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer


class TestPromptConfirm:
    QUESTION = "Continue"
    ANSWER_FROM = "--yes"

    @pytest.mark.parametrize(("default", "hint"), [(True, "[Y/n]"), (False, "[y/N]")])
    def test_the_question_line_shows_the_default_in_capitals(
        self,
        terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]],
        default: bool,
        hint: str,
    ) -> None:
        console, out, _ = terminal([""])
        ConfirmPrompt(console, self.QUESTION, self.ANSWER_FROM, default=default).ask()
        assert f"{self.QUESTION} {hint}" in out.getvalue()

    @pytest.mark.parametrize(
        ("typed", "expected"),
        [
            ("y", ConfirmAnswer.YES),
            ("Y", ConfirmAnswer.YES),
            ("yes", ConfirmAnswer.YES),
            ("YES", ConfirmAnswer.YES),
            ("n", ConfirmAnswer.NO),
            ("No", ConfirmAnswer.NO),
        ],
    )
    def test_a_typed_answer_gives_yes_or_no(
        self,
        terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]],
        typed: str,
        expected: ConfirmAnswer,
    ) -> None:
        console, _, _ = terminal([typed])
        assert ConfirmPrompt(console, self.QUESTION, self.ANSWER_FROM).ask() == expected

    @pytest.mark.parametrize(("default", "expected"), [(True, ConfirmAnswer.YES), (False, ConfirmAnswer.NO)])
    def test_enter_takes_the_default(
        self,
        terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]],
        default: bool,
        expected: ConfirmAnswer,
    ) -> None:
        console, _, _ = terminal([""])
        assert ConfirmPrompt(console, self.QUESTION, self.ANSWER_FROM, default=default).ask() == expected

    def test_an_unknown_answer_warns_naming_y_and_n_and_asks_again(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal(["maybe", "y"])
        assert ConfirmPrompt(console, self.QUESTION, self.ANSWER_FROM).ask() == ConfirmAnswer.YES
        screen = out.getvalue()
        warning = screen.split("⚠️ warning", 1)[1].split(self.QUESTION, 1)[0]
        assert "y" in warning
        assert "n" in warning
        assert screen.count(self.QUESTION) == 2

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("mode", ["stdin-not-tty", "flag", "ci"])
    def test_without_a_terminal_it_returns_unattended_and_touches_nothing(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]], mode: str
    ) -> None:
        console, out, keys = terminal(["y"], mode)
        assert ConfirmPrompt(console, self.QUESTION, self.ANSWER_FROM).ask() == ConfirmAnswer.UNATTENDED
        assert out.getvalue() == ""
        assert keys.tell() == 0
