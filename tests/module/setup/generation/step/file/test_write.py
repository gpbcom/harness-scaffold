from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.module.setup.generation.step.file.exception import SEStepWriterUnmanagedFile, SEStepWriterUnwritable
from hscaffold.module.setup.generation.step.file.file import StepFiles

Batch = List[Tuple[ManagedFile, bytes]]


class TestStepFilesWrite:
    def _batch(self, *items: Tuple[str, bytes]) -> Batch:
        return [
            (
                ManagedFile(path=path, tool="claude-code", kind=ManagedFileKind.SKELETON, template="t", override=None),
                content,
            )
            for path, content in items
        ]

    def _step_files(self) -> StepFiles:
        return StepFiles("0.1.0")

    def _tree(self, root: Path) -> List[str]:
        return sorted(str(p.relative_to(root)) for p in root.rglob("*"))

    def test_a_batch_is_written_in_nested_folders_and_listed_in_the_manifest(self, tmp_path: Path) -> None:
        files = self._batch(("a/b/one.txt", b"one"), ("two.txt", b"two"))

        manifest = self._step_files().write(tmp_path, AiToolScope.PROJECT, files)

        assert (tmp_path / "a" / "b" / "one.txt").read_bytes() == b"one"
        assert (tmp_path / "two.txt").read_bytes() == b"two"
        expected = {"a/b/one.txt": TextFile().digest(b"one"), "two.txt": TextFile().digest(b"two")}
        assert {entry.path: entry.hash for entry in manifest.files} == expected
        saved = json.loads((tmp_path / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        assert {entry["path"]: entry["hash"] for entry in saved["files"]} == expected

    def test_on_file_is_called_once_per_path_in_path_order(self, tmp_path: Path) -> None:
        files = self._batch(("b.txt", b"b"), ("a.txt", b"a"), ("c/d.txt", b"d"))
        seen: List[str] = []

        self._step_files().write(tmp_path, AiToolScope.PROJECT, files, on_file=seen.append)

        assert seen == ["a.txt", "b.txt", "c/d.txt"]

    def test_a_second_write_of_the_same_batch_changes_no_byte(self, tmp_path: Path) -> None:
        files = self._batch(("a/one.txt", b"one"), ("two.txt", b"two"))
        step_files = self._step_files()
        step_files.write(tmp_path, AiToolScope.PROJECT, files)
        before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}

        step_files.write(tmp_path, AiToolScope.PROJECT, files)

        after = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
        assert after == before

    def test_an_unmanaged_file_with_other_bytes_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        (tmp_path / "mine.txt").write_bytes(b"mine")
        files = self._batch(("a.txt", b"a"), ("mine.txt", b"theirs"), ("z/z.txt", b"z"))

        with pytest.raises(SEStepWriterUnmanagedFile) as raised:
            self._step_files().write(tmp_path, AiToolScope.PROJECT, files)

        assert "mine.txt" in raised.value.cause
        assert (tmp_path / "mine.txt").read_bytes() == b"mine"
        assert self._tree(tmp_path) == ["mine.txt"]

    def test_an_unmanaged_file_holding_the_bytes_to_write_is_accepted(self, tmp_path: Path) -> None:
        (tmp_path / "same.txt").write_bytes(b"same")
        files = self._batch(("same.txt", b"same"), ("other.txt", b"other"))

        manifest = self._step_files().write(tmp_path, AiToolScope.PROJECT, files)

        assert (tmp_path / "same.txt").read_bytes() == b"same"
        assert sorted(entry.path for entry in manifest.files) == ["other.txt", "same.txt"]

    def test_a_file_the_manifest_already_lists_is_rewritten(self, tmp_path: Path) -> None:
        step_files = self._step_files()
        step_files.write(tmp_path, AiToolScope.PROJECT, self._batch(("a.txt", b"old")))

        manifest = step_files.write(tmp_path, AiToolScope.PROJECT, self._batch(("a.txt", b"new")))

        assert (tmp_path / "a.txt").read_bytes() == b"new"
        assert manifest.files[0].hash == TextFile().digest(b"new")

    def test_a_parent_that_is_a_file_raises_and_removes_what_this_call_created(self, tmp_path: Path) -> None:
        (tmp_path / "blocked").write_bytes(b"in the way")
        files = self._batch(("a/b/one.txt", b"one"), ("blocked/x/two.txt", b"two"))

        with pytest.raises(SEStepWriterUnwritable) as raised:
            self._step_files().write(tmp_path, AiToolScope.PROJECT, files)

        assert "blocked/x/two.txt" in raised.value.cause
        assert self._tree(tmp_path) == ["blocked"]
        assert (tmp_path / "blocked").read_bytes() == b"in the way"
        assert not list(tmp_path.rglob("*.hscaffold-tmp"))

    def test_unmanaged_lists_the_sorted_refused_paths(self, tmp_path: Path) -> None:
        (tmp_path / "z.txt").write_bytes(b"x")
        (tmp_path / "a.txt").write_bytes(b"x")
        (tmp_path / "folder").mkdir()
        (tmp_path / "ok.txt").write_bytes(b"ok")
        files = self._batch(("z.txt", b"y"), ("ok.txt", b"ok"), ("a.txt", b"y"), ("folder", b"y"), ("new.txt", b"n"))

        refused = self._step_files().unmanaged(tmp_path, files)

        assert refused == ["a.txt", "folder", "z.txt"]
