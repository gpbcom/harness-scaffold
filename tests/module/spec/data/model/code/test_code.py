from __future__ import annotations

import logging
from pathlib import Path

import pytest

from hscaffold.module.spec.data.model.code.code import DataModelCode
from tests.module.spec.data.model.check.helpers import DataModelProject


class TestDataModelCode:
    def _write(self, root: Path, relative: str, text: str = "x = 1\n") -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_the_skipped_folders_are_git_venv_and_node_modules(self) -> None:
        assert DataModelCode.SKIPPED == (".git", ".venv", "node_modules")

    def test_each_file_of_the_pack_extensions_is_read_with_its_relative_path_and_its_text(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/pkg/a.py", "class A: ...\n")
        self._write(tmp_path, "notes.txt")
        pack = DataModelProject.StandInPack()

        DataModelCode(tmp_path).models([pack])

        assert pack.calls == [("src/pkg/a.py", "class A: ...\n")]

    def test_the_git_venv_node_modules_and_hidden_folders_are_not_walked(self, tmp_path: Path) -> None:
        for folder in (".git", ".venv", "node_modules", ".hidden", "a/.cache", "a/node_modules"):
            self._write(tmp_path, f"{folder}/skipped.py")
        self._write(tmp_path, "a/kept.py")
        pack = DataModelProject.StandInPack()

        DataModelCode(tmp_path).models([pack])

        assert [path for path, _ in pack.calls] == ["a/kept.py"]

    def test_a_file_that_cannot_be_decoded_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._write(tmp_path, "good.py")
        (tmp_path / "bad.py").write_bytes(b"\xff\xfe\x00 not utf-8 \x80")
        pack = DataModelProject.StandInPack()

        with caplog.at_level(logging.WARNING):
            DataModelCode(tmp_path).models([pack])

        assert [path for path, _ in pack.calls] == ["good.py"]
        assert any(record.levelno == logging.WARNING and "bad.py" in record.getMessage() for record in caplog.records)

    def test_the_models_are_sorted_by_file_then_by_line(self, tmp_path: Path) -> None:
        for relative in ("a/z.py", "a/b.py", "c.py"):
            self._write(tmp_path, relative)
        make = DataModelProject.code_model
        pack = DataModelProject.StandInPack(
            {
                "a/z.py": [make("Late", 9, ["x"], "a/z.py"), make("Early", 2, ["x"], "a/z.py")],
                "a/b.py": [make("Middle", 5, ["x"], "a/b.py")],
                "c.py": [make("Last", 1, ["x"], "c.py")],
            }
        )

        models = DataModelCode(tmp_path).models([pack])

        assert [(model.file, model.line) for model in models] == [
            ("a/b.py", 5),
            ("a/z.py", 2),
            ("a/z.py", 9),
            ("c.py", 1),
        ]

    def test_each_pack_reads_only_the_files_of_its_extensions_and_the_results_are_merged_in_order(
        self, tmp_path: Path
    ) -> None:
        self._write(tmp_path, "one.py")
        self._write(tmp_path, "two.ts")
        make = DataModelProject.code_model
        python = DataModelProject.StandInPack({"one.py": [make("One", 4, ["a"], "one.py")]})
        typescript = DataModelProject.StandInPack({"two.ts": [make("Two", 1, ["b"], "two.ts")]}, extensions=[".ts"])

        models = DataModelCode(tmp_path).models([python, typescript])

        assert [path for path, _ in python.calls] == ["one.py"]
        assert [path for path, _ in typescript.calls] == ["two.ts"]
        assert [(model.file, model.line) for model in models] == [("one.py", 4), ("two.ts", 1)]

    def test_no_pack_gives_no_model(self, tmp_path: Path) -> None:
        self._write(tmp_path, "one.py")
        assert DataModelCode(tmp_path).models([]) == []

    def test_no_file_is_written(self, tmp_path: Path) -> None:
        self._write(tmp_path, "one.py")
        before = sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*"))
        DataModelCode(tmp_path).models([DataModelProject.StandInPack()])
        assert sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*")) == before
