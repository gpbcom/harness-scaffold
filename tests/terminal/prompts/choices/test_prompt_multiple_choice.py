from __future__ import annotations

import io
from typing import Callable, Tuple

import pytest

from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.prompts.choices.prompt_multiple_choice import MultipleChoicePrompt


class TestPromptMultipleChoice:
    QUESTION = "Packs"
    ANSWER_FROM = "the harness.yaml key packs"
    CHOICES = ["python", "node", "go", "rust"]

    def _prompt(self, console: TerminalConsole) -> MultipleChoicePrompt:
        return MultipleChoicePrompt(console, self.QUESTION, self.ANSWER_FROM, self.CHOICES, defaults=["node"])

    @pytest.mark.parametrize("mode", ["interactive", "plain"])
    def test_each_choice_is_numbered_and_marked_with_a_symbol(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]], mode: str
    ) -> None:
        console, out, _ = terminal([""], mode)
        self._prompt(console).ask()
        screen = out.getvalue()
        assert "1. [ ] python" in screen
        assert "2. [x] node" in screen
        assert "3. [ ] go" in screen
        assert "4. [ ] rust" in screen

    def test_the_question_shows_the_default_numbers(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal([""])
        self._prompt(console).ask()
        assert f"{self.QUESTION} (numbers separated by commas) [2]" in out.getvalue()

    def test_enter_returns_the_defaults(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, _, _ = terminal([""])
        assert self._prompt(console).ask() == ["node"]

    @pytest.mark.parametrize("typed", ["1,3", "3 1", "3, 1", "1,1,3"])
    def test_numbers_give_the_choices_in_offered_order(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]], typed: str
    ) -> None:
        console, _, _ = terminal([typed])
        assert self._prompt(console).ask() == ["python", "go"]

    @pytest.mark.parametrize("typed", ["7", "a", "0", "1,7"])
    def test_a_bad_answer_is_refused_naming_the_range_and_asked_again(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]], typed: str
    ) -> None:
        console, out, _ = terminal([typed, "4"])
        assert self._prompt(console).ask() == ["rust"]
        screen = out.getvalue()
        assert "⚠️ warning" in screen
        assert "1 to 4" in screen
        assert screen.count(self.QUESTION) == 2
