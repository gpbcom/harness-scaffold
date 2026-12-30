from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.verdict.fingerprint.fingerprint import CodeFingerprint

PATHS = ["a.py", "src/b.py"]


class TestCodeFingerprint:
    def _write(self, root: Path, name: str, content: bytes) -> Path:
        path = root.joinpath(*name.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def _sample(self, root: Path) -> None:
        self._write(root, "a.py", b"first\r\nsecond\r\n")
        self._write(root, "src/b.py", b"third\n")

    def _snapshot(self, root: Path) -> Dict[str, Tuple[int, bytes]]:
        return {
            path.relative_to(root).as_posix(): (path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else b"")
            for path in root.rglob("*")
        }

    def test_the_same_files_and_bytes_give_the_same_digest_twice(self, tmp_path: Path) -> None:
        self._sample(tmp_path / "one")
        self._sample(tmp_path / "two")

        first = CodeFingerprint(tmp_path / "one").digest(PATHS)

        assert re.fullmatch(r"[0-9a-f]{64}", first)
        assert CodeFingerprint(tmp_path / "one").digest(PATHS) == first
        assert CodeFingerprint(tmp_path / "two").digest(list(reversed(PATHS))) == first

    @pytest.mark.parametrize(
        "content",
        [b"first\r\nsecond\r\n!", b"First\r\nsecond\r\n", b"first\nsecond\n", b""],
        ids=["one-added-byte", "one-changed-byte", "other-newlines", "emptied"],
    )
    def test_changed_bytes_change_the_digest(self, tmp_path: Path, content: bytes) -> None:
        self._sample(tmp_path)
        before = CodeFingerprint(tmp_path).digest(PATHS)

        self._write(tmp_path, "a.py", content)

        assert CodeFingerprint(tmp_path).digest(PATHS) != before

    def test_the_path_of_a_file_is_part_of_the_digest(self, tmp_path: Path) -> None:
        self._write(tmp_path, "a.py", b"same\n")
        self._write(tmp_path, "c.py", b"same\n")
        fingerprint = CodeFingerprint(tmp_path)

        assert fingerprint.digest(["a.py"]) != fingerprint.digest(["c.py"])

    def test_an_added_file_changes_the_digest(self, tmp_path: Path) -> None:
        self._sample(tmp_path)
        before = CodeFingerprint(tmp_path).digest(["src/"])

        self._write(tmp_path, "src/new.py", b"")

        assert CodeFingerprint(tmp_path).digest(["src/"]) != before

    @pytest.mark.parametrize("paths", [PATHS, ["a.py", "src/"]], ids=["listed", "in-a-folder"])
    def test_a_removed_file_changes_the_digest(self, tmp_path: Path, paths: List[str]) -> None:
        self._sample(tmp_path)
        before = CodeFingerprint(tmp_path).digest(paths)

        tmp_path.joinpath("src", "b.py").unlink()

        assert CodeFingerprint(tmp_path).digest(paths) != before

    def test_a_missing_file_counts_as_absent_and_raises_nothing(self, tmp_path: Path) -> None:
        fingerprint = CodeFingerprint(tmp_path)

        absent = fingerprint.digest(["gone.py"])
        self._write(tmp_path, "gone.py", b"")

        assert re.fullmatch(r"[0-9a-f]{64}", absent)
        assert fingerprint.digest(["gone.py"]) != absent

    def test_a_folder_path_covers_the_files_below_it(self, tmp_path: Path) -> None:
        self._sample(tmp_path)
        nested = self._write(tmp_path, "src/deep/er/c.py", b"one\n")
        fingerprint = CodeFingerprint(tmp_path)
        before = fingerprint.digest(["src/"])

        assert fingerprint.files(["src/"]) == ["src/b.py", "src/deep/er/c.py"]
        nested.write_bytes(b"two\n")
        assert fingerprint.digest(["src/"]) != before

    def test_the_files_are_sorted_relative_posix_paths_each_once(self, tmp_path: Path) -> None:
        self._sample(tmp_path)
        self._write(tmp_path, "src/a.py", b"")

        files = CodeFingerprint(tmp_path).files(["src/", "src/b.py", "gone.py", "a.py", "a.py"])

        assert files == ["a.py", "gone.py", "src/a.py", "src/b.py"]

    def test_the_digest_never_writes_a_file(self, tmp_path: Path) -> None:
        self._sample(tmp_path)
        before = self._snapshot(tmp_path)

        CodeFingerprint(tmp_path).digest(["a.py", "src/", "gone.py", "nowhere/"])

        assert self._snapshot(tmp_path) == before
