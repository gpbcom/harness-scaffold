from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

import pytest

from tests.packaging.checksum.conftest import SCRIPT


class TestChecksumFile:
    NAMES = [
        "harness_scaffold-1.2.3-py3-none-any.whl",
        "harness_scaffold-1.2.3.tar.gz",
        "hscaffold-1.2.3-linux-x86_64.tar.gz",
        "hscaffold-1.2.3-windows-x86_64.zip",
    ]

    def _run(self, env_extra: Dict[str, str], tmp_path: Path) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with the environment variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env.update(env_extra)
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
            cwd=tmp_path,
        )

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("hscaffold-1.2.3-linux-x86_64.tar.gz", "archive"),
            ("hscaffold-1.2.3-windows-x86_64.zip", "archive"),
            ("harness_scaffold-1.2.3-py3-none-any.whl", "wheel"),
            ("harness_scaffold-1.2.3.tar.gz", "sdist"),
            ("harness-scaffold-1.2.3.tar.gz", "sdist"),
            ("notes.txt", None),
            ("SHA256SUMS", None),
        ],
    )
    def test_each_name_is_classified_by_kind(
        self, sums: ModuleType, tmp_path: Path, name: str, expected: Optional[str]
    ) -> None:
        assert sums.ChecksumFile(tmp_path).kind(name) == expected

    def test_artefacts_are_the_four_files_sorted(self, sums: ModuleType, release: Path) -> None:
        (release / "SHA256SUMS").write_text("old\n", encoding="utf-8")
        found: List[str] = [path.name for path in sums.ChecksumFile(release).artefacts()]
        assert found == self.NAMES

    def test_lines_hold_the_digest_two_spaces_and_the_name(self, sums: ModuleType, release: Path) -> None:
        lines = sums.ChecksumFile(release).lines()
        assert len(lines) == 4
        for line, name in zip(lines, self.NAMES, strict=True):
            digest = hashlib.sha256((release / name).read_bytes()).hexdigest()
            assert re.fullmatch(r"[0-9a-f]{64}  .+", line)
            assert line == f"{digest}  {name}"

    def test_write_gives_one_line_per_artefact_and_a_final_newline(self, sums: ModuleType, release: Path) -> None:
        path = sums.ChecksumFile(release).write()
        raw = path.read_bytes()
        assert path == release / "SHA256SUMS"
        assert raw.endswith(b"\n")
        assert b"\r" not in raw
        assert raw.decode("utf-8").splitlines() == sums.ChecksumFile(release).lines()

    def test_a_second_write_gives_the_same_bytes_and_never_sums_itself(self, sums: ModuleType, release: Path) -> None:
        first = sums.ChecksumFile(release).write().read_bytes()
        second = sums.ChecksumFile(release).write().read_bytes()
        assert first == second
        assert b"SHA256SUMS" not in second

    def test_an_existing_file_is_replaced(self, sums: ModuleType, release: Path) -> None:
        (release / "SHA256SUMS").write_text("stale\n", encoding="utf-8")
        content = sums.ChecksumFile(release).write().read_text(encoding="utf-8")
        assert "stale" not in content
        assert len(content.splitlines()) == 4

    def test_a_missing_folder_is_refused(self, sums: ModuleType, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            sums.ChecksumFile(tmp_path / "absent").artefacts()

    def test_an_unknown_file_is_refused_by_name(self, sums: ModuleType, release: Path) -> None:
        (release / "stray.txt").write_text("x", encoding="utf-8")
        with pytest.raises(ValueError, match=r"stray\.txt"):
            sums.ChecksumFile(release).artefacts()

    @pytest.mark.parametrize(
        ("missing", "kind"),
        [
            ("hscaffold-1.2.3-linux-x86_64.tar.gz", "archive"),
            ("hscaffold-1.2.3-windows-x86_64.zip", "archive"),
            ("harness_scaffold-1.2.3-py3-none-any.whl", "wheel"),
            ("harness_scaffold-1.2.3.tar.gz", "sdist"),
        ],
    )
    def test_a_release_missing_a_kind_is_refused_by_kind(
        self, sums: ModuleType, release: Path, missing: str, kind: str
    ) -> None:
        (release / missing).unlink()
        if kind == "archive":
            (release / "hscaffold-1.2.3-linux-x86_64.tar.gz").unlink(missing_ok=True)
            (release / "hscaffold-1.2.3-windows-x86_64.zip").unlink(missing_ok=True)
        with pytest.raises(ValueError, match=kind):
            sums.ChecksumFile(release).artefacts()

    def test_main_writes_the_sentence_and_appends_it_to_the_summary(self, release: Path, tmp_path: Path) -> None:
        summary = tmp_path / "summary.md"
        result = self._run({"HSCAFFOLD_RELEASE_FOLDER": str(release), "GITHUB_STEP_SUMMARY": str(summary)}, tmp_path)
        sentence = f"Wrote SHA256SUMS with 4 lines in {release}."
        assert result.returncode == 0
        assert sentence in result.stdout
        assert sentence in summary.read_text(encoding="utf-8")
        assert (release / "SHA256SUMS").is_file()

    def test_main_returns_one_with_the_message_on_an_incomplete_release(self, release: Path, tmp_path: Path) -> None:
        (release / "harness_scaffold-1.2.3-py3-none-any.whl").unlink()
        result = self._run({"HSCAFFOLD_RELEASE_FOLDER": str(release)}, tmp_path)
        assert result.returncode == 1
        assert "wheel" in result.stdout
