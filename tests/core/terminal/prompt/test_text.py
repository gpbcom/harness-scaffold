from __future__ import annotations

import io
from typing import Callable, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.text import TextPrompt


class TestPromptText:
    QUESTION = "Project name"
    ANSWER_FROM = "--config harness.yaml"

    def test_the_question_line_shows_the_default_and_the_help_hint(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal([""])
        TextPrompt(console, self.QUESTION, self.ANSWER_FROM, default="my-app", help_text="Help.").ask()
        assert "[my-app]" in out.getvalue()
        assert "(? for help)" in out.getvalue()

    def test_enter_takes_the_default(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, _, _ = terminal([""])
        assert TextPrompt(console, self.QUESTION, self.ANSWER_FROM, default="my-app").ask() == "my-app"

    def test_a_typed_value_is_returned_stripped(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, _, _ = terminal(["  other-app  "])
        assert TextPrompt(console, self.QUESTION, self.ANSWER_FROM, default="my-app").ask() == "other-app"

    def test_enter_without_a_default_warns_and_asks_again(
        self, terminal: Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]
    ) -> None:
        console, out, _ = terminal(["", "my-app"])
        assert TextPrompt(console, self.QUESTION, self.ANSWER_FROM).ask() == "my-app"
        assert "⚠️ warning" in out.getvalue()
        assert "An answer is needed." in out.getvalue()
        assert out.getvalue().count(self.QUESTION) == 2
