from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from tests.e2e.benchmark.probe.probe import ProbeRunner


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-ins are shebang scripts.")
class TestProbeRunner:
    def _runner(self, values: Optional[Dict[str, str]] = None) -> ProbeRunner:
        return ProbeRunner(dict(os.environ), values if values is not None else {})

    def _python(self, code: str, *arguments: str) -> List[str]:
        return [sys.executable, "-c", code, *arguments]

    @pytest.mark.parametrize(
        "code", ["print(3)", "print('checking'); print(3); print()"], ids=["only line", "last non-empty line"]
    )
    def test_a_probe_whose_last_line_is_a_number_gives_that_number(self, tmp_path: Path, code: str) -> None:
        assert self._runner().value([self._python(code)], tmp_path) == 3.0

    @pytest.mark.parametrize(
        "code", ["print('ok')", "print(3); print('done')", "pass"], ids=["text", "text after number", "silent"]
    )
    def test_a_probe_that_passes_without_a_last_number_gives_1(self, tmp_path: Path, code: str) -> None:
        assert self._runner().value([self._python(code)], tmp_path) == 1.0

    def test_the_value_is_the_last_command_s_run_in_order_in_the_project(self, tmp_path: Path) -> None:
        first = self._python("open('count.txt', 'w', encoding='utf-8').write('5'); print(2)")
        second = self._python("print(open('count.txt', encoding='utf-8').read())")

        value = self._runner().value([first, second], tmp_path)

        assert value == 5.0
        assert (tmp_path / "count.txt").is_file()

    @pytest.mark.parametrize(
        "failing",
        [[sys.executable, "-c", "print(3); raise SystemExit(1)"], ["hscaffold-no-such-program"]],
        ids=["non-zero exit", "not found"],
    )
    def test_a_failing_command_gives_0_and_stops_the_probe(self, tmp_path: Path, failing: List[str]) -> None:
        second = self._python("open('ran.txt', 'w', encoding='utf-8').close()")

        value = self._runner().value([failing, second], tmp_path)

        assert value == 0.0
        assert not (tmp_path / "ran.txt").exists()

    def test_a_probe_without_commands_gives_0(self, tmp_path: Path) -> None:
        assert self._runner().value([], tmp_path) == 0.0

    def test_the_placeholders_are_replaced_in_each_argument(self, tmp_path: Path) -> None:
        command = self._python("import sys; print(sys.argv[1])", "{size}")

        assert self._runner({"size": "7"}).value([command], tmp_path) == 7.0

    def test_a_placeholder_without_a_value_is_refused_by_its_name(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="size"):
            self._runner().value([self._python("pass", "{size}")], tmp_path)
