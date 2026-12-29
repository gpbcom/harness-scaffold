from __future__ import annotations

import hashlib
import os
import stat
import sys
from pathlib import Path
from typing import Iterator, List

import pytest

from hscaffold.model.module.qa.runner.enums import IncidentReason
from hscaffold.module.qa.runner.exception import SEQaRunnerIsolationAborted
from hscaffold.module.qa.runner.export.export import SpecExport


class TestSpecExport:
    @pytest.fixture
    def export(self) -> SpecExport:
        return SpecExport([".py", ".ts", ".js"])

    @pytest.fixture
    def source(self, tmp_path: Path) -> Path:
        folder = tmp_path / "source"
        (folder / "f01" / "use-cases").mkdir(parents=True)
        (folder / "mockups").mkdir()
        (folder / "f01" / "use-cases" / "uc-01.md").write_text("# Use case\n", encoding="utf-8")
        (folder / "f01" / "data.json").write_text('{"a": 1}', encoding="utf-8")
        (folder / "mockups" / "screen.html").write_text("<html></html>", encoding="utf-8")
        return folder

    @pytest.fixture
    def targets(self, export: SpecExport) -> Iterator[List[Path]]:
        built: List[Path] = []
        yield built
        for folder in built:
            export.remove(folder)

    @staticmethod
    def expected_checksum(folder: Path) -> str:
        text = ""
        for path in sorted(item for item in folder.rglob("*") if item.is_file()):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            text += f"{digest}  {path.relative_to(folder).as_posix()}\n"
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def test_build_copies_every_file_and_returns_the_checksum(
        self, export: SpecExport, source: Path, tmp_path: Path, targets: List[Path]
    ) -> None:
        target = tmp_path / "export"
        targets.append(target)
        checksum = export.build(source, target)
        assert (target / "f01" / "use-cases" / "uc-01.md").read_text(encoding="utf-8") == "# Use case\n"
        assert (target / "f01" / "data.json").read_text(encoding="utf-8") == '{"a": 1}'
        assert (target / "mockups" / "screen.html").read_text(encoding="utf-8") == "<html></html>"
        assert checksum == export.checksum(target)

    def test_the_checksum_follows_the_documented_formula(
        self, export: SpecExport, source: Path, tmp_path: Path, targets: List[Path]
    ) -> None:
        target = tmp_path / "export"
        targets.append(target)
        checksum = export.build(source, target)
        assert len(checksum) == 64
        assert checksum == checksum.lower()
        int(checksum, 16)
        assert checksum == self.expected_checksum(source)

    def test_two_exports_of_the_same_source_share_a_checksum(
        self, export: SpecExport, source: Path, tmp_path: Path, targets: List[Path]
    ) -> None:
        first = tmp_path / "first"
        second = tmp_path / "second"
        targets.extend([first, second])
        assert export.build(source, first) == export.build(source, second)

    def test_a_changed_byte_gives_another_checksum(self, export: SpecExport, source: Path) -> None:
        before = export.checksum(source)
        (source / "f01" / "data.json").write_text('{"a": 2}', encoding="utf-8")
        assert export.checksum(source) != before

    def test_a_renamed_file_gives_another_checksum(self, export: SpecExport, source: Path) -> None:
        before = export.checksum(source)
        (source / "f01" / "data.json").rename(source / "f01" / "other.json")
        assert export.checksum(source) != before

    def test_every_exported_file_is_read_only(
        self, export: SpecExport, source: Path, tmp_path: Path, targets: List[Path]
    ) -> None:
        target = tmp_path / "export"
        targets.append(target)
        export.build(source, target)
        files = [path for path in target.rglob("*") if path.is_file()]
        assert len(files) == 3
        for path in files:
            assert stat.S_IMODE(path.stat().st_mode) == 0o444
        for path in [target, *(item for item in target.rglob("*") if item.is_dir())]:
            assert stat.S_IMODE(path.stat().st_mode) == 0o555
        if sys.platform != "win32" and os.geteuid() != 0:
            assert not os.access(files[0], os.W_OK)

    @pytest.mark.parametrize("name", ["handler.py", "handler.PY", "handler.Py", "handler.ts", "handler.js"])
    def test_a_code_file_aborts_the_export_and_leaves_nothing(
        self, export: SpecExport, source: Path, tmp_path: Path, name: str
    ) -> None:
        (source / "api").mkdir()
        secret = "SECRET_BODY_OF_THE_CODE"
        (source / "api" / name).write_text(secret, encoding="utf-8")
        target = tmp_path / "export"
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            export.build(source, target)
        assert raised.value.reason == IncidentReason.CODE_FILE
        assert raised.value.path == f"api/{name}"
        assert f"api/{name}" in str(raised.value)
        assert secret not in str(raised.value)
        assert not target.exists()

    def test_the_first_code_file_in_sorted_order_is_named(
        self, export: SpecExport, source: Path, tmp_path: Path
    ) -> None:
        (source / "api").mkdir()
        (source / "api" / "handler.py").write_text("x = 1", encoding="utf-8")
        (source / "zz.py").write_text("y = 2", encoding="utf-8")
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            export.build(source, tmp_path / "export")
        assert raised.value.path == "api/handler.py"

    def test_a_symbolic_link_is_refused(self, export: SpecExport, source: Path, tmp_path: Path) -> None:
        link = source / "link.md"
        try:
            link.symlink_to(source / "f01" / "data.json")
        except OSError:
            pytest.skip("a symbolic link cannot be made here")
        target = tmp_path / "export"
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            export.build(source, target)
        assert raised.value.reason == IncidentReason.CODE_FILE
        assert raised.value.path == "link.md"
        assert not target.exists()

    def test_verify_accepts_the_matching_checksum(
        self, export: SpecExport, source: Path, tmp_path: Path, targets: List[Path]
    ) -> None:
        target = tmp_path / "export"
        targets.append(target)
        export.verify(target, export.build(source, target))

    def test_verify_refuses_a_different_checksum(
        self, export: SpecExport, source: Path, tmp_path: Path, targets: List[Path]
    ) -> None:
        target = tmp_path / "export"
        targets.append(target)
        export.build(source, target)
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            export.verify(target, "0" * 64)
        assert raised.value.reason == IncidentReason.CHECKSUM_MISMATCH

    def test_remove_deletes_the_read_only_export(self, export: SpecExport, source: Path, tmp_path: Path) -> None:
        target = tmp_path / "export"
        export.build(source, target)
        export.remove(target)
        assert not target.exists()

    def test_remove_does_nothing_for_a_missing_folder(self, export: SpecExport, tmp_path: Path) -> None:
        export.remove(tmp_path / "missing")
        assert not (tmp_path / "missing").exists()
