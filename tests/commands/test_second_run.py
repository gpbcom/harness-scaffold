from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import List, Tuple

import pytest


class TestSecondRun:
    ARGUMENTS = [["--version"], ["--help"]]

    def _script(self) -> str:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None, "The console script hscaffold is not installed."
        return script

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes, int]]:
        entries = []
        for path in sorted(folder.rglob("*")):
            data = b"" if path.is_dir() else path.read_bytes()
            entries.append((str(path.relative_to(folder)), data, path.stat().st_mtime_ns))
        return entries

    def _run(self, arguments: List[str], folder: Path) -> Tuple[int, str, str]:
        environment = {**os.environ, "NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}
        result = subprocess.run(
            [self._script(), *arguments],
            cwd=folder,
            capture_output=True,
            timeout=60,
            env=environment,
            check=False,
        )
        return (
            result.returncode,
            result.stdout.decode("utf-8", errors="replace"),
            result.stderr.decode("utf-8", errors="replace"),
        )

    @pytest.mark.parametrize("arguments", ARGUMENTS)
    def test_a_second_run_gives_the_same_output_and_exit_code(self, arguments: List[str], tmp_path: Path) -> None:
        first = self._run(arguments, tmp_path)
        second = self._run(arguments, tmp_path)
        assert first[0] == 0
        assert second == first

    @pytest.mark.parametrize("arguments", ARGUMENTS)
    def test_a_second_run_leaves_the_working_folder_unchanged(self, arguments: List[str], tmp_path: Path) -> None:
        before = self._snapshot(tmp_path)
        self._run(arguments, tmp_path)
        self._run(arguments, tmp_path)
        assert self._snapshot(tmp_path) == before == []
