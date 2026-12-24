from __future__ import annotations

import pytest

from tests.core.terminal.output.view.activity.activity.helpers import (
    PLAIN_FULL,
    plain_output,
    terminal_output,
    text_of,
    the_full_screen,
)


class TestActivitySnapshot:
    def test_the_plain_screen_is_the_same_bytes_on_every_system(self) -> None:
        assert plain_output(the_full_screen()).encode("utf-8") == text_of(PLAIN_FULL).encode("utf-8")

    def test_no_color_on_a_terminal_prints_the_same_snapshot(self, monkeypatch: pytest.MonkeyPatch) -> None:
        written = terminal_output(monkeypatch, the_full_screen(), 100, {"NO_COLOR": "1"})
        assert written == text_of(PLAIN_FULL)
