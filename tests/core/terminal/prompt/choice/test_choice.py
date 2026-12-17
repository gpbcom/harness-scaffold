from __future__ import annotations

import io
from typing import Callable, Tuple

import pytest

from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt


class TestPromptChoice:
    QUESTION = "Host"
    ANSWER_FROM = "the harness.yaml key project.host"
    CHOICES = ["github", "gitlab", "bitbucket"]

    def _prompt(self, console: TerminalConsole) -> ChoicePrompt:
        return ChoicePrompt(console, self.QUESTION, self.ANSWER_FROM, self.CHOICES, default="github")

    def test_the_question_shows_the_choices_and_the_default(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal([""])
        self._prompt(console).ask()
        assert "(github/gitlab/bitbucket)" in out.getvalue()
        assert "[github]" in out.getvalue()

    def test_enter_takes_the_default(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, _, _ = terminal([""])
        assert self._prompt(console).ask() == "github"

    def test_a_choice_is_matched_ignoring_case(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, _, _ = terminal(["GitLab"])
        assert self._prompt(console).ask() == "gitlab"

    def test_an_unknown_value_is_refused_with_the_allowed_values_and_asked_again(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal(["svn", "bitbucket"])
        assert self._prompt(console).ask() == "bitbucket"
        screen = out.getvalue()
        warning = screen.split("⚠️ warning", 1)[1].split(self.QUESTION, 1)[0]
        assert "svn" in warning
        assert all(choice in warning for choice in self.CHOICES)
        assert screen.count(self.QUESTION) == 2

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("mode", ["stdin-not-tty", "flag", "ci"])
    def test_without_a_terminal_it_raises(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]], mode: str
    ) -> None:
        console, _, keys = terminal(["github"], mode)
        with pytest.raises(SETerminalNonInteractiveError):
            self._prompt(console).ask()
        assert keys.tell() == 0
