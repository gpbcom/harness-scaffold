from __future__ import annotations

import logging
from typing import List, NoReturn

import pytest

from hscaffold.core.terminal.version.flag.flag import VersionFlag


class TestVersionFlag:
    def _stop(self, calls: List[int]) -> NoReturn:
        calls.append(1)
        raise SystemExit(0)

    def test_a_flag_not_given_writes_nothing_and_never_stops(self, capsys: pytest.CaptureFixture[str]) -> None:
        calls: List[int] = []
        VersionFlag("hscaffold", "1.2.3").show(False, lambda: self._stop(calls))
        assert capsys.readouterr().out == ""
        assert calls == []

    def test_a_flag_given_writes_the_name_and_version_once_then_stops_once(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        calls: List[int] = []
        with pytest.raises(SystemExit):
            VersionFlag("hscaffold", "1.2.3").show(True, lambda: self._stop(calls))
        assert capsys.readouterr().out == "hscaffold 1.2.3\n"
        assert calls == [1]

    def test_the_logger_passed_to_the_constructor_is_kept(self) -> None:
        logger = logging.getLogger("a-test-logger")
        assert VersionFlag("hscaffold", "1.2.3", logger).logger is logger
