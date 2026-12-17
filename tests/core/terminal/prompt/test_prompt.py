from __future__ import annotations

import io
from typing import Callable, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.text import TextPrompt


class TestPrompt:
    QUESTION = "Project name"

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("mode", ["stdin-not-tty", "flag", "ci"])
    @pytest.mark.parametrize("answer_from", ["--config harness.yaml", "the harness.yaml key project.name"])
    def test_a_prompt_without_a_terminal_raises_and_names_how_to_answer(
        self,
        terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]],
        mode: str,
        answer_from: str,
    ) -> None:
        console, _, _ = terminal(["ignored"], mode)
        with pytest.raises(SETerminalNonInteractiveError) as raised:
            TextPrompt(console, self.QUESTION, answer_from).ask()
        assert raised.value.exit_code == ExitCode.USAGE
        assert answer_from in raised.value.action
        assert self.QUESTION in raised.value.cause

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("mode", ["stdin-not-tty", "flag", "ci"])
    def test_a_prompt_without_a_terminal_writes_and_reads_nothing(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]], mode: str
    ) -> None:
        console, out, keys = terminal(["ignored"], mode)
        with pytest.raises(SETerminalNonInteractiveError):
            TextPrompt(console, self.QUESTION, "--config harness.yaml").ask()
        assert out.getvalue() == ""
        assert keys.tell() == 0

    def test_end_of_input_while_interactive_raises(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, _, _ = terminal([])
        with pytest.raises(SETerminalNonInteractiveError):
            TextPrompt(console, self.QUESTION, "--config harness.yaml").ask()

    def test_a_question_mark_shows_the_help_and_asks_again(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal(["?", "my-app"])
        prompt = TextPrompt(console, self.QUESTION, "--config harness.yaml", help_text="The name of the project.")
        assert prompt.ask() == "my-app"
        assert "\u2139\ufe0f information" in out.getvalue()
        assert "The name of the project." in out.getvalue()
        assert out.getvalue().count(self.QUESTION) == 2

    def test_a_question_mark_without_a_help_line_is_an_ordinary_answer(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal(["?"])
        assert TextPrompt(console, self.QUESTION, "--config harness.yaml").ask() == "?"
        assert "information" not in out.getvalue()
