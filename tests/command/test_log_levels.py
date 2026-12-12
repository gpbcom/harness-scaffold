from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import List, Optional, Tuple

import pytest


class TestLogLevels:
    VARIABLE = "HSCAFFOLD_LOG_LEVEL"

    def _script(self) -> str:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None, "The console script hscaffold is not installed."
        return script

    def _run(self, arguments: List[str], folder: Path, level: Optional[str]) -> Tuple[int, bytes, List[str]]:
        environment = {key: value for key, value in os.environ.items() if key != self.VARIABLE}
        environment.update({"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"})
        if level is not None:
            environment[self.VARIABLE] = level
        result = subprocess.run(
            [self._script(), *arguments],
            cwd=folder,
            capture_output=True,
            timeout=60,
            env=environment,
            check=False,
        )
        return result.returncode, result.stdout, result.stderr.decode("utf-8", errors="replace").splitlines()

    @pytest.mark.parametrize("argument", ["--version", "--help"])
    def test_stdout_is_the_same_bytes_at_debug_and_at_error(self, argument: str, tmp_path: Path) -> None:
        debug_code, debug_out, _ = self._run([argument], tmp_path, "DEBUG")
        error_code, error_out, _ = self._run([argument], tmp_path, "ERROR")
        assert debug_code == error_code == 0
        assert debug_out == error_out

    @pytest.mark.parametrize("argument", ["--version", "--help"])
    def test_debug_lines_reach_stderr_at_debug_and_none_at_error(self, argument: str, tmp_path: Path) -> None:
        _, _, debug_err = self._run([argument], tmp_path, "DEBUG")
        _, _, error_err = self._run([argument], tmp_path, "ERROR")
        assert any(line.startswith("DEBUG hscaffold") for line in debug_err)
        assert error_err == []

    def test_an_unset_level_writes_nothing_to_stderr(self, tmp_path: Path) -> None:
        code, _, err = self._run(["--version"], tmp_path, None)
        assert code == 0
        assert err == []

    def test_info_shows_info_lines_and_no_debug_lines(self, tmp_path: Path) -> None:
        _, _, err = self._run(["--version"], tmp_path, "INFO")
        assert any(line.startswith("INFO ") for line in err)
        assert not any(line.startswith("DEBUG ") for line in err)

    def test_a_lower_case_level_behaves_as_upper_case(self, tmp_path: Path) -> None:
        _, _, err = self._run(["--version"], tmp_path, "debug")
        assert any(line.startswith("DEBUG hscaffold") for line in err)

    def test_an_unknown_level_gives_one_warning_without_the_value(self, tmp_path: Path) -> None:
        code, out, err = self._run(["--version"], tmp_path, "LOUD")
        _, unset_out, _ = self._run(["--version"], tmp_path, None)
        assert code == 0
        assert out == unset_out
        assert len(err) == 1
        assert err[0].startswith("WARNING ")
        assert self.VARIABLE in err[0]
        assert "LOUD" not in err[0]

    @pytest.mark.parametrize("level", ["DEBUG", "ERROR"])
    def test_a_usage_error_exits_2_with_nothing_on_stdout(self, level: str, tmp_path: Path) -> None:
        code, out, _ = self._run(["--no-such-option"], tmp_path, level)
        assert code == 2
        assert out == b""
