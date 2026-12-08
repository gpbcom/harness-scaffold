from __future__ import annotations

import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.commands.init.init import InitCommand


class TestInitCommand:
    ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}

    def _script(self) -> str:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None
        return script

    def _clean_environment(self) -> Dict[str, str]:
        inherited = {key: value for key, value in os.environ.items() if key != "CI"}
        return {**inherited, **self.ENVIRONMENT}

    def _run(self, arguments: List[str], folder: Path) -> Tuple[int, str]:
        home = folder.parent / "home"
        home.mkdir(exist_ok=True)
        result = subprocess.run(
            [self._script(), *arguments],
            cwd=folder.parent,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=60,
            env={**os.environ, **self.ENVIRONMENT, "HOME": str(home)},
            check=False,
        )
        return result.returncode, (result.stdout + result.stderr).decode("utf-8", errors="replace")

    def test_the_command_is_named_init_and_has_its_help(self) -> None:
        assert InitCommand.NAME == "init"
        assert InitCommand.HELP == "Set up the harness and the skeleton of a new project."
        assert InitCommand.FOLDER_HELP == "Folder of the new project, the current folder when omitted."

    def test_without_a_terminal_it_exits_2_asks_nothing_and_writes_nothing(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        code, output = self._run(["init", str(folder)], folder)
        assert code == 2
        assert "No terminal found" in " ".join(output.split())
        assert "Project name" not in output
        assert list(folder.iterdir()) == []

    def test_the_main_help_lists_the_command(self, tmp_path: Path) -> None:
        code, output = self._run(["--help"], tmp_path)
        assert code == 0
        assert "init" in output

    def test_the_command_help_shows_the_folder_argument(self, tmp_path: Path) -> None:
        code, output = self._run(["init", "--help"], tmp_path)
        assert code == 0
        assert "Usage:" in output
        assert "Set up the harness" in " ".join(output.split())

    @pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs a pseudo-terminal")
    def test_through_a_terminal_a_folder_holding_a_project_exits_1_and_names_the_folder(self, tmp_path: Path) -> None:
        pty = pytest.importorskip("pty")
        folder = tmp_path / "holder"
        folder.mkdir()
        (folder / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
        master, slave = pty.openpty()
        try:
            process = subprocess.Popen(
                [self._script(), "init", str(folder)],
                stdin=slave,
                stdout=slave,
                stderr=slave,
                env={**self._clean_environment(), "HOME": str(tmp_path)},
            )
            os.close(slave)
            chunks: List[bytes] = []
            while True:
                try:
                    data = os.read(master, 4096)
                except OSError:
                    break
                if not data:
                    break
                chunks.append(data)
            code = process.wait(timeout=60)
        finally:
            os.close(master)
        output = b"".join(chunks).decode("utf-8", errors="replace")
        assert code == 1
        assert "".join(str(folder).split()) in "".join(output.split())
        assert "Project name" not in output
