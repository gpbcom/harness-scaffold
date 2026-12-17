from __future__ import annotations

import asyncio
import logging
import sys
import time
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.extension.adapter.ai.version.factory.factory import ToolVersionProbeFactory
from hscaffold.extension.adapter.ai.version.probe import ToolVersionProbe


class TestToolVersionProbe:
    def _script(self, folder: Path, body: str) -> str:
        script = folder / "version_tool.py"
        script.write_text(body, encoding="utf-8")
        return str(script)

    def _probe(self, folder: Path, body: str, timeout_s: float = 30) -> ToolVersionProbe:
        return ToolVersionProbeFactory(sys.executable, self._script(folder, body), timeout_s).create()

    def _version(self, probe: ToolVersionProbe) -> Optional[str]:
        asyncio.run(probe.execute())
        return probe.version

    def _warnings(self, caplog: pytest.LogCaptureFixture) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    def test_it_is_an_async_runnable(self, tmp_path: Path) -> None:
        assert isinstance(self._probe(tmp_path, "pass"), AsyncRunnable)

    def test_the_version_is_the_first_non_empty_line_of_the_standard_output(self, tmp_path: Path) -> None:
        body = "import sys\nsys.stdout.write('\\n  \\ntool 4.5.6\\nsecond\\n')\nsys.stderr.write('error 9.9\\n')\n"
        assert self._version(self._probe(tmp_path, body)) == "tool 4.5.6"

    def test_the_version_comes_from_the_error_output_when_the_output_is_empty(self, tmp_path: Path) -> None:
        body = "import sys\nsys.stderr.write('\\ntool 7.8.9\\n')\n"
        assert self._version(self._probe(tmp_path, body)) == "tool 7.8.9"

    def test_a_failed_exit_gives_no_version_and_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        body = "import sys\nprint('tool 1.0.0')\nsys.exit(3)\n"
        with caplog.at_level(logging.DEBUG):
            assert self._version(self._probe(tmp_path, body)) is None
        assert any("exited with code 3" in message for message in self._warnings(caplog))

    def test_an_empty_output_gives_no_version_and_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            assert self._version(self._probe(tmp_path, "print()\n")) is None
        assert any("gave no version" in message for message in self._warnings(caplog))

    def test_a_tool_past_the_timeout_is_killed_and_gives_no_version(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        probe = self._probe(tmp_path, "import time\ntime.sleep(60)\n", timeout_s=0.5)
        started = time.monotonic()
        with caplog.at_level(logging.DEBUG):
            assert self._version(probe) is None
        assert time.monotonic() - started < 20
        assert probe.process is not None
        assert probe.process.returncode is not None
        assert any("within 0.5 seconds" in message for message in self._warnings(caplog))

    def test_an_executable_that_cannot_start_gives_no_version_and_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        probe = ToolVersionProbeFactory(str(tmp_path / "missing-tool"), "--version", 30).create()
        with caplog.at_level(logging.DEBUG):
            assert self._version(probe) is None
        assert any("cannot be read" in message for message in self._warnings(caplog))

    def test_close_before_initialize_raises_nothing(self, tmp_path: Path) -> None:
        probe = self._probe(tmp_path, "pass")
        asyncio.run(probe.close())
        assert probe.version is None

    def test_the_output_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            assert self._version(self._probe(tmp_path, "print('VERSION-MARKER-5531')\n")) == "VERSION-MARKER-5531"
        assert not any("VERSION-MARKER-5531" in record.getMessage() for record in caplog.records)
