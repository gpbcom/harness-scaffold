from __future__ import annotations

import io
from logging import getLogger

import pytest

from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.modes.mode import ModeProbe
from hscaffold.terminal.views.view import TerminalView
from tests.terminal.views.echo_view import EchoView


class TestTerminalView:
    def test_the_base_cannot_be_built_without_display(self) -> None:
        with pytest.raises(TypeError):
            TerminalView()  # type: ignore[abstract]

    def test_a_view_prints_through_the_console_it_is_given(self) -> None:
        output = io.StringIO()
        probe = ModeProbe(environment={"NO_COLOR": "1", "TERM": "dumb"}, stdout=output, stdin=io.StringIO())
        EchoView(TerminalConsole(probe=probe)).display("hello")
        assert output.getvalue() == "hello\n"

    def test_a_view_builds_its_own_console_and_logger_by_default(self) -> None:
        view = EchoView()
        assert isinstance(view.console, TerminalConsole)
        assert view.logger is getLogger("hscaffold.terminal.views.view")

    def test_a_view_keeps_the_logger_it_is_given(self) -> None:
        logger = getLogger("a-test-logger")
        assert EchoView(logger=logger).logger is logger
