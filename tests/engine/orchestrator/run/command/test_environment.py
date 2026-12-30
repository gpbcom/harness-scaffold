from __future__ import annotations

# Standard library imports
import asyncio
import os
import sys
import tempfile
from pathlib import Path
from typing import List, Mapping, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory


class TestFixedCommandEnvironment:
    GIVEN = "HSCAFFOLD_TEST_GIVEN"
    INHERITED = "HSCAFFOLD_TEST_INHERITED"

    def _output(self, code: str, cwd: Path, environment: Optional[Mapping[str, str]]) -> List[str]:
        command = FixedCommandFactory([sys.executable, "-c", code], cwd, environment=environment).create()
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.exit_code == 0
        return command.result.output.splitlines()

    def _printing(self, variable: str) -> str:
        return f"import os; print(os.environ.get('{variable}', 'absent'))"

    def test_a_given_variable_reaches_the_process(self, tmp_path: Path) -> None:
        output = self._output(self._printing(self.GIVEN), tmp_path, {self.GIVEN: "a value"})
        assert output == ["a value"]

    def test_a_given_variable_overrides_the_inherited_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(self.INHERITED, "inherited")
        output = self._output(self._printing(self.INHERITED), tmp_path, {self.INHERITED: "given"})
        assert output == ["given"]

    def test_an_inherited_variable_is_still_seen(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(self.INHERITED, "inherited")
        output = self._output(self._printing(self.INHERITED), tmp_path, {self.GIVEN: "a value"})
        assert output == ["inherited"]

    def test_the_environment_of_the_engine_is_left_unchanged(self, tmp_path: Path) -> None:
        self._output("pass", tmp_path, {self.GIVEN: "a value"})
        assert self.GIVEN not in os.environ

    def test_without_an_environment_the_process_inherits_that_of_the_engine(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(self.INHERITED, "inherited")
        output = self._output(self._printing(self.INHERITED), tmp_path, None)
        assert output == ["inherited"]

    def test_a_temporary_file_stays_in_the_scratch_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        shared = tmp_path / "shared"
        scratch = tmp_path / "tree.tmp"
        shared.mkdir()
        scratch.mkdir()
        for variable in ("TEMP", "TMP", "TMPDIR"):
            monkeypatch.setenv(variable, str(shared))
        monkeypatch.setattr(tempfile, "tempdir", None)
        before = sorted(os.listdir(tempfile.gettempdir()))
        code = "import os, tempfile; handle, path = tempfile.mkstemp(); os.close(handle); print(path)"
        environment = {"TEMP": str(scratch), "TMP": str(scratch), "TMPDIR": str(scratch)}
        written = Path(self._output(code, tmp_path, environment)[0])
        assert written.parent.samefile(scratch)
        assert [entry.name for entry in scratch.iterdir()] == [written.name]
        assert sorted(os.listdir(tempfile.gettempdir())) == before
