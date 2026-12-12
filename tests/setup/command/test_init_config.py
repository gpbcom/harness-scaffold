from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import List, Tuple


class TestInitConfig:
    COBOL_FILE = (
        "project:\n"
        "  name: demo\n"
        "languages:\n"
        "  - cobol\n"
        "git:\n"
        "  host: plain\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools: []\n"
    )

    def _script(self) -> str:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None, "The console script hscaffold is not installed."
        return script

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes]]:
        return [
            (str(path.relative_to(folder)), b"" if path.is_dir() else path.read_bytes())
            for path in sorted(folder.rglob("*"))
        ]

    def _run(self, arguments: List[str], cwd: Path, home: Path) -> Tuple[int, str, str]:
        environment = {**os.environ, "NO_COLOR": "1", "HOME": str(home), "USERPROFILE": str(home)}
        result = subprocess.run(
            [self._script(), *arguments],
            cwd=cwd,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=120,
            env=environment,
            check=False,
        )
        return (
            result.returncode,
            result.stdout.decode("utf-8", errors="replace"),
            result.stderr.decode("utf-8", errors="replace"),
        )

    def _cobol_folder(self, tmp_path: Path) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        (folder / "harness.yaml").write_text(self.COBOL_FILE, encoding="utf-8")
        return folder

    def test_the_help_lists_the_config_option(self, tmp_path: Path) -> None:
        code, stdout, stderr = self._run(["init", "--help"], tmp_path, tmp_path)
        assert code == 0
        assert "--config" in stdout + stderr

    def test_a_missing_file_is_refused_and_the_folder_is_unchanged(self, tmp_path: Path) -> None:
        folder = tmp_path / "empty"
        folder.mkdir()
        other = tmp_path / "other"
        other.mkdir()
        target = other / "harness.yaml"
        code, stdout, stderr = self._run(["init", "--config", str(target)], folder, tmp_path)
        assert code == 2
        assert str(target) in stdout + stderr
        assert self._snapshot(folder) == []

    def test_an_unknown_language_is_refused_without_a_question(self, tmp_path: Path) -> None:
        folder = self._cobol_folder(tmp_path)
        code, stdout, stderr = self._run(["init", "--config", "harness.yaml"], folder, tmp_path)
        output = stdout + stderr
        assert code == 2
        assert "languages" in output
        assert "cobol" in output
        assert "?" not in output
        assert [path.name for path in folder.iterdir()] == ["harness.yaml"]

    def test_a_folder_argument_from_another_working_folder_gives_the_same_refusal(self, tmp_path: Path) -> None:
        folder = self._cobol_folder(tmp_path)
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        arguments = ["init", str(folder), "--config", str(folder / "harness.yaml")]
        code, stdout, stderr = self._run(arguments, elsewhere, tmp_path)
        output = stdout + stderr
        assert code == 2
        assert "languages" in output
        assert "cobol" in output
        assert [path.name for path in folder.iterdir()] == ["harness.yaml"]
        assert list(elsewhere.iterdir()) == []
