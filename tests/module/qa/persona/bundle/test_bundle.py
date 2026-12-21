from __future__ import annotations

import re
from pathlib import Path
from typing import List

import pytest

from hscaffold.module.qa.persona.bundle.bundle import SpecBundle
from hscaffold.module.qa.persona.exception import SEPersonaSpecsMissing


class TestSpecBundle:
    PERSONA = "01-users/personas/u01-field-technician.md"
    USE_CASE = "02-functional/f01-orders/use-cases/uc-f1-01-place-an-order.md"
    README = "README.md"
    HIDDEN = ".cache/state.md"

    def _write(self, folder: Path, relative: str, text: bytes) -> Path:
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text)
        return path

    def _specs(self, root: Path) -> Path:
        folder = root / "specs"
        self._write(folder, self.PERSONA, b"# U01 Field technician\n\nWorks in the field.\n")
        self._write(folder, self.USE_CASE, b"# UC-F1-01 Place an order\n\nThe main flow.\n")
        self._write(folder, self.README, b"# Specifications\n")
        self._write(folder, self.HIDDEN, b"# Hidden\n")
        return folder

    def _relative(self, folder: Path, paths: List[Path]) -> List[str]:
        return [path.relative_to(folder).as_posix() for path in paths]

    def test_ids_are_sorted_and_distinct(self, tmp_path: Path) -> None:
        folder = self._specs(tmp_path)
        self._write(folder, "01-users/personas/u01-field-technician-copy.md", b"# U01 again\n")
        assert SpecBundle(folder).ids() == ["U01", "UC-F1-01"]

    def test_files_leave_out_the_hidden_folder_and_are_sorted(self, tmp_path: Path) -> None:
        folder = self._specs(tmp_path)
        names = self._relative(folder, SpecBundle(folder).files())
        assert names == sorted(names)
        assert names == sorted([self.PERSONA, self.USE_CASE, self.README])
        assert self.HIDDEN not in names

    def test_checksum_is_64_lower_case_hex_characters(self, tmp_path: Path) -> None:
        checksum = SpecBundle(self._specs(tmp_path)).checksum()
        assert re.fullmatch(r"[0-9a-f]{64}", checksum)

    def test_checksum_is_stable_across_two_calls(self, tmp_path: Path) -> None:
        bundle = SpecBundle(self._specs(tmp_path))
        assert bundle.checksum() == bundle.checksum()

    def test_checksum_ignores_the_hidden_folder(self, tmp_path: Path) -> None:
        folder = self._specs(tmp_path)
        before = SpecBundle(folder).checksum()
        self._write(folder, self.HIDDEN, b"# Changed\n")
        assert SpecBundle(folder).checksum() == before

    def test_checksum_is_unchanged_by_windows_line_ends(self, tmp_path: Path) -> None:
        unix = self._specs(tmp_path / "unix")
        windows = self._specs(tmp_path / "windows")
        path = windows / self.PERSONA
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        assert SpecBundle(windows).checksum() == SpecBundle(unix).checksum()

    def test_checksum_changes_when_a_page_text_changes(self, tmp_path: Path) -> None:
        folder = self._specs(tmp_path)
        before = SpecBundle(folder).checksum()
        self._write(folder, self.PERSONA, b"# U01 Field technician\n\nWorks at night.\n")
        assert SpecBundle(folder).checksum() != before

    def test_checksum_changes_when_a_page_name_changes(self, tmp_path: Path) -> None:
        folder = self._specs(tmp_path)
        before = SpecBundle(folder).checksum()
        path = folder / self.PERSONA
        path.rename(path.with_name("u01-site-technician.md"))
        assert SpecBundle(folder).checksum() != before

    def test_export_copies_exactly_the_files_at_the_same_paths(self, tmp_path: Path) -> None:
        folder = self._specs(tmp_path)
        bundle = SpecBundle(folder)
        target = tmp_path / "out" / "read-only"
        assert bundle.export(target) == target
        exported = sorted(path.relative_to(target).as_posix() for path in target.rglob("*") if path.is_file())
        assert exported == self._relative(folder, bundle.files())
        for path in bundle.files():
            assert (target / path.relative_to(folder)).read_bytes() == path.read_bytes()

    @pytest.mark.parametrize("method", ["files", "ids", "checksum"])
    def test_a_missing_folder_is_refused(self, tmp_path: Path, method: str) -> None:
        bundle = SpecBundle(tmp_path / "nowhere")
        with pytest.raises(SEPersonaSpecsMissing):
            getattr(bundle, method)()

    def test_a_missing_folder_is_refused_on_export(self, tmp_path: Path) -> None:
        with pytest.raises(SEPersonaSpecsMissing):
            SpecBundle(tmp_path / "nowhere").export(tmp_path / "out")
