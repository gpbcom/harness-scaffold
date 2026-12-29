from __future__ import annotations

import hashlib
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.board.release.artefact.file.file import ArtefactFile
from hscaffold.module.board.release.artefact.checksum.checksum import ArtefactChecksums
from hscaffold.module.board.release.artefact.exception import SEArtefactFileMissingError


class TestArtefactChecksums:
    PATTERNS = ["dist/*.whl", "dist/*.tar.gz"]

    @staticmethod
    def _a_file(folder: Path, name: str, content: bytes = b"content") -> Path:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def test_the_matching_files_are_found_sorted(self, tmp_path: Path) -> None:
        wheel = self._a_file(tmp_path, "dist/demo-1.2.0-py3-none-any.whl")
        sdist = self._a_file(tmp_path, "dist/demo-1.2.0.tar.gz")
        other = self._a_file(tmp_path, "dist/another-1.2.0.tar.gz")
        self._a_file(tmp_path, "dist/notes.txt")

        assert ArtefactChecksums().find(tmp_path, self.PATTERNS) == [other, wheel, sdist]

    def test_a_file_two_patterns_match_is_found_once(self, tmp_path: Path) -> None:
        sdist = self._a_file(tmp_path, "dist/demo-1.2.0.tar.gz")

        assert ArtefactChecksums().find(tmp_path, ["dist/*.tar.gz", "dist/demo-*"]) == [sdist]

    def test_a_pattern_that_matches_no_file_is_refused(self, tmp_path: Path) -> None:
        self._a_file(tmp_path, "dist/demo-1.2.0.tar.gz")

        with pytest.raises(SEArtefactFileMissingError):
            ArtefactChecksums().find(tmp_path, self.PATTERNS)

    def test_each_file_is_recorded_in_order_with_its_relative_path_and_checksum(self, tmp_path: Path) -> None:
        second = self._a_file(tmp_path, "dist/b.tar.gz", b"second")
        first = self._a_file(tmp_path, "dist/a.whl", b"first")

        records = ArtefactChecksums().record("pkg", [second, first], tmp_path)

        assert records == [
            ArtefactFile(artefact="pkg", path="dist/b.tar.gz", sha256=hashlib.sha256(b"second").hexdigest()),
            ArtefactFile(artefact="pkg", path="dist/a.whl", sha256=hashlib.sha256(b"first").hexdigest()),
        ]

    def test_a_file_larger_than_one_chunk_is_hashed_whole(self, tmp_path: Path) -> None:
        content = bytes(range(256)) * (ArtefactChecksums.CHUNK_SIZE_BYTES // 256) + b"tail"
        path = self._a_file(tmp_path, "app", content)

        records = ArtefactChecksums().record("pkg", [path], tmp_path)

        assert [record.sha256 for record in records] == [hashlib.sha256(content).hexdigest()]

    def test_a_file_that_does_not_exist_is_not_recorded(self, tmp_path: Path) -> None:
        with pytest.raises(SEArtefactFileMissingError):
            ArtefactChecksums().record("pkg", [tmp_path / "dist" / "missing.whl"], tmp_path)

    def test_a_file_outside_the_root_is_not_recorded(self, tmp_path: Path) -> None:
        outside = self._a_file(tmp_path, "outside/app")
        root = tmp_path / "root"
        root.mkdir()

        with pytest.raises(SEArtefactFileMissingError):
            ArtefactChecksums().record("pkg", [outside], root)

    def test_the_checksums_are_written_one_line_per_file_sorted_by_path(self, tmp_path: Path) -> None:
        files = self._records(["dist/b.tar.gz", "dist/a.whl"])
        out_dir = tmp_path / "out" / "release"

        written = ArtefactChecksums().write(files, out_dir)

        assert written == out_dir / "sha256sums.txt"
        assert written.read_bytes() == f"{'b' * 64}  dist/a.whl\n{'a' * 64}  dist/b.tar.gz\n".encode()

    def test_two_writes_give_the_same_bytes(self, tmp_path: Path) -> None:
        files = self._records(["dist/b.tar.gz", "dist/a.whl"])

        first = ArtefactChecksums().write(files, tmp_path).read_bytes()
        second = ArtefactChecksums().write(list(reversed(files)), tmp_path).read_bytes()

        assert first == second

    @staticmethod
    def _records(paths: List[str]) -> List[ArtefactFile]:
        return [ArtefactFile(artefact="pkg", path=path, sha256="ab"[index] * 64) for index, path in enumerate(paths)]
