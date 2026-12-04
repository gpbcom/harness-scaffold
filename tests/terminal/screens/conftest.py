from __future__ import annotations

import io
from typing import Callable, Tuple

import pytest


@pytest.fixture
def terminal_streams(monkeypatch: pytest.MonkeyPatch) -> Callable[[str], Tuple[io.StringIO, io.StringIO]]:
    """Build a terminal's two streams: a stdout and a stdin holding the keys, both reporting a TTY."""

    def build(keys: str) -> Tuple[io.StringIO, io.StringIO]:
        out = io.StringIO()
        stdin = io.StringIO(keys)
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(stdin, "isatty", lambda: True)
        return out, stdin

    return build
