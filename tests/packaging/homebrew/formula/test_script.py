from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Dict

import pytest


class TestHomebrewFormulaScript:
    ROOT = Path(__file__).resolve().parents[4]
    SCRIPT = ROOT / "packaging" / "homebrew" / "formula.py"
    VERSION = "1.2.3"
    SUM = "ab" * 32

    def _run(self, tmp_path: Path, **variables: str) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process, with the variables given and no other ``HSCAFFOLD_*``."""
        env: Dict[str, str] = {key: value for key, value in os.environ.items() if not key.startswith("HSCAFFOLD_")}
        env.update(variables)
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            env=env,
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    def _sums(self, tmp_path: Path, content: str) -> Path:
        """Write a SHA256SUMS file."""
        path = tmp_path / "SHA256SUMS"
        path.write_text(content, encoding="utf-8")
        return path

    def _good(self, tmp_path: Path) -> Path:
        """Write a SHA256SUMS file with one archive."""
        return self._sums(tmp_path, f"{self.SUM}  hscaffold-{self.VERSION}-linux-x86_64.tar.gz\n")

    def test_a_formula_is_written_and_its_path_printed(self, tmp_path: Path) -> None:
        folder = tmp_path / "out"
        result = self._run(
            tmp_path,
            HSCAFFOLD_RELEASE_VERSION=self.VERSION,
            HSCAFFOLD_RELEASE_SUMS=str(self._good(tmp_path)),
            HSCAFFOLD_RELEASE_URL="https://example.org/dl",
            HSCAFFOLD_FORMULA_FOLDER=str(folder),
        )
        assert result.returncode == 0
        assert result.stdout.strip() == str(folder / "hscaffold.rb")
        assert 'url "https://example.org/dl/hscaffold-1.2.3-linux-x86_64.tar.gz"' in (
            folder / "hscaffold.rb"
        ).read_text(encoding="utf-8")

    @pytest.mark.parametrize("missing", ["HSCAFFOLD_RELEASE_VERSION", "HSCAFFOLD_RELEASE_SUMS"])
    def test_a_missing_required_variable_exits_with_2(self, tmp_path: Path, missing: str) -> None:
        variables = {
            "HSCAFFOLD_RELEASE_VERSION": self.VERSION,
            "HSCAFFOLD_RELEASE_SUMS": str(self._good(tmp_path)),
            "HSCAFFOLD_FORMULA_FOLDER": str(tmp_path / "out"),
        }
        del variables[missing]
        result = self._run(tmp_path, **variables)
        assert result.returncode == 2
        assert missing in result.stdout
        assert not (tmp_path / "out").exists()

    def test_a_malformed_sums_file_exits_with_1_and_writes_nothing(self, tmp_path: Path) -> None:
        sums = self._sums(tmp_path, f"{'a' * 63}  hscaffold-{self.VERSION}-linux-x86_64.tar.gz\n")
        result = self._run(
            tmp_path,
            HSCAFFOLD_RELEASE_VERSION=self.VERSION,
            HSCAFFOLD_RELEASE_SUMS=str(sums),
            HSCAFFOLD_FORMULA_FOLDER=str(tmp_path / "out"),
        )
        assert result.returncode == 1
        assert not (tmp_path / "out" / "hscaffold.rb").exists()

    def test_a_missing_sums_file_exits_with_1_and_writes_nothing(self, tmp_path: Path) -> None:
        result = self._run(
            tmp_path,
            HSCAFFOLD_RELEASE_VERSION=self.VERSION,
            HSCAFFOLD_RELEASE_SUMS=str(tmp_path / "missing"),
            HSCAFFOLD_FORMULA_FOLDER=str(tmp_path / "out"),
        )
        assert result.returncode == 1
        assert not (tmp_path / "out" / "hscaffold.rb").exists()
