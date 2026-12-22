from __future__ import annotations

# Standard library imports
import io
import os
import sys
from typing import Dict, TextIO

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.mode.mode import ModeProbe

RICH_ENVIRONMENT: Dict[str, str] = {"TERM": "xterm-256color"}


def a_tty(monkeypatch: pytest.MonkeyPatch) -> io.StringIO:
    stream = io.StringIO()
    monkeypatch.setattr(stream, "isatty", lambda: True)
    return stream


def a_tty_with_encoding(monkeypatch: pytest.MonkeyPatch, encoding: str) -> io.TextIOWrapper:
    stream = io.TextIOWrapper(io.BytesIO(), encoding=encoding)
    monkeypatch.setattr(stream, "isatty", lambda: True)
    return stream


class TestModeProbe:
    def test_rich_mode_is_interactive_and_not_plain(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), a_tty(monkeypatch))
        assert probe.is_plain() is False
        assert probe.is_interactive() is True

    def test_stdout_that_is_not_a_terminal_is_plain(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, io.StringIO(), a_tty(monkeypatch))
        assert probe.is_plain() is True

    @pytest.mark.parametrize(
        "environment",
        [
            {"TERM": "xterm", "NO_COLOR": "1"},
            {"TERM": "dumb"},
            {"TERM": " DUMB "},
            {"TERM": "xterm", "CI": "true"},
        ],
    )
    def test_plain_triggers_of_the_environment(
        self, monkeypatch: pytest.MonkeyPatch, environment: Dict[str, str]
    ) -> None:
        probe = ModeProbe(environment, a_tty(monkeypatch), a_tty(monkeypatch))
        assert probe.is_plain() is True

    def test_the_help_is_rich_on_a_rich_terminal(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), a_tty(monkeypatch))
        assert probe.help_markup() == "rich"

    @pytest.mark.parametrize("environment", [{"TERM": "xterm", "NO_COLOR": "1"}, {"TERM": "dumb"}])
    def test_the_help_is_plain_text_in_plain_mode(
        self, monkeypatch: pytest.MonkeyPatch, environment: Dict[str, str]
    ) -> None:
        assert ModeProbe(environment, a_tty(monkeypatch), a_tty(monkeypatch)).help_markup() is None
        assert ModeProbe(RICH_ENVIRONMENT, io.StringIO(), a_tty(monkeypatch)).help_markup() is None

    def test_the_plain_option_is_plain(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), a_tty(monkeypatch), plain=True)
        assert probe.is_plain() is True

    def test_the_non_interactive_option_is_plain(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), a_tty(monkeypatch), non_interactive=True)
        assert probe.is_plain() is True

    def test_stdin_that_is_not_a_terminal_is_plain(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), io.StringIO())
        assert probe.is_plain() is True

    @pytest.mark.parametrize("encoding", ["cp1252", "ascii"])
    def test_a_stream_that_is_not_utf_8_is_plain(self, monkeypatch: pytest.MonkeyPatch, encoding: str) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty_with_encoding(monkeypatch, encoding), a_tty(monkeypatch))
        assert probe.is_plain() is True

    @pytest.mark.parametrize("variable", ["NO_COLOR", "CI"])
    def test_an_empty_variable_changes_nothing(self, monkeypatch: pytest.MonkeyPatch, variable: str) -> None:
        environment = {"TERM": "xterm", variable: ""}
        probe = ModeProbe(environment, a_tty(monkeypatch), a_tty(monkeypatch))
        assert probe.is_plain() is False
        assert probe.is_interactive() is True

    def test_the_non_interactive_option_is_not_interactive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), a_tty(monkeypatch), non_interactive=True)
        assert probe.is_interactive() is False

    def test_a_non_empty_ci_is_not_interactive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe({"CI": "1"}, a_tty(monkeypatch), a_tty(monkeypatch))
        assert probe.is_interactive() is False

    def test_stdin_that_is_not_a_terminal_is_not_interactive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), io.StringIO())
        assert probe.is_interactive() is False

    def test_stdin_read_from_the_null_device_is_not_interactive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        with open(os.devnull, encoding="utf-8") as stdin:
            probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), stdin)
            assert probe.is_interactive() is False

    def test_a_closed_stdin_is_not_interactive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        stdin = a_tty(monkeypatch)
        stdin.close()
        probe = ModeProbe(RICH_ENVIRONMENT, a_tty(monkeypatch), stdin)
        assert probe.is_interactive() is False

    @pytest.mark.parametrize("encoding", ["utf-8", "UTF8"])
    def test_a_utf_8_stream_gives_utf_8(self, encoding: str) -> None:
        probe = ModeProbe({}, io.TextIOWrapper(io.BytesIO(), encoding=encoding))
        assert probe.encoding() == "utf-8"

    def test_a_stream_without_encoding_gives_utf_8(self) -> None:
        assert ModeProbe({}, io.StringIO()).encoding() == "utf-8"

    def test_a_cp1252_stream_gives_cp1252(self) -> None:
        probe = ModeProbe({}, io.TextIOWrapper(io.BytesIO(), encoding="cp1252"))
        assert probe.encoding() == "cp1252"

    def test_the_width_is_unknown_when_stdout_is_not_a_terminal(self) -> None:
        assert ModeProbe({"COLUMNS": "120"}, io.StringIO()).width() is None

    @pytest.mark.parametrize("columns", [120, 79, 40])
    def test_the_width_is_the_columns_variable_on_a_terminal(
        self, monkeypatch: pytest.MonkeyPatch, columns: int
    ) -> None:
        probe = ModeProbe({"COLUMNS": str(columns)}, a_tty(monkeypatch))
        assert probe.width() == columns

    @pytest.mark.parametrize("columns", ["39", "abc"])
    def test_a_too_narrow_or_invalid_width_is_unknown(self, monkeypatch: pytest.MonkeyPatch, columns: str) -> None:
        probe = ModeProbe({"COLUMNS": columns}, a_tty(monkeypatch))
        assert probe.width() is None

    def test_the_width_is_read_again_at_each_call(self, monkeypatch: pytest.MonkeyPatch) -> None:
        environment = {"COLUMNS": "120"}
        probe = ModeProbe(environment, a_tty(monkeypatch))
        assert probe.width() == 120
        environment["COLUMNS"] = "80"
        assert probe.width() == 80

    def test_streams_left_unset_are_the_standard_ones_at_call_time(self, capsys: pytest.CaptureFixture[str]) -> None:
        probe = ModeProbe({})
        assert probe.out_stream() is sys.stdout
        assert probe.in_stream() is sys.stdin

    @pytest.mark.skipif(sys.platform == "win32", reason="pseudo-terminals exist on Linux and macOS only")
    def test_a_real_pseudo_terminal_is_rich(self) -> None:
        pty = pytest.importorskip("pty")
        in_master, in_slave = pty.openpty()
        out_master, out_slave = pty.openpty()
        stdin: TextIO = os.fdopen(in_slave, "r", encoding="utf-8")
        stdout: TextIO = os.fdopen(out_slave, "w", encoding="utf-8")
        try:
            probe = ModeProbe({"TERM": "xterm"}, stdout, stdin)
            assert probe.is_interactive() is True
            assert probe.is_plain() is False
        finally:
            stdin.close()
            stdout.close()
            os.close(in_master)
            os.close(out_master)
