from __future__ import annotations

from typing import List, NoReturn

import pytest

from hscaffold.core.terminal.version.version import PackageVersion


class TestShow:
    def _stop(self, calls: List[int]) -> NoReturn:
        calls.append(1)
        raise SystemExit(0)

    def test_a_flag_not_given_writes_nothing_and_never_stops(self, capsys: pytest.CaptureFixture[str]) -> None:
        calls: List[int] = []
        PackageVersion().show("hscaffold", False, lambda: self._stop(calls))
        assert capsys.readouterr().out == ""
        assert calls == []

    def test_a_flag_given_writes_the_name_and_version_once_then_stops_once(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        calls: List[int] = []
        with pytest.raises(SystemExit):
            PackageVersion().show("hscaffold", True, lambda: self._stop(calls))
        assert capsys.readouterr().out == f"hscaffold {PackageVersion().read()}\n"
        assert calls == [1]
