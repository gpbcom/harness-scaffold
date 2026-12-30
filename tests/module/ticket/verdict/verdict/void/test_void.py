from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord
from hscaffold.module.ticket.verdict.fingerprint.fingerprint import CodeFingerprint
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.verdict.verdict.helpers import TICKET, a_file

FILES = ["src/a.py", "src/pkg/"]


class TestVerdictVoid:
    def _write_code(self, root: Path) -> None:
        folder = root / "src" / "pkg"
        folder.mkdir(parents=True)
        (root / "src" / "a.py").write_bytes(b"value = 1\r\n")
        (folder / "b.py").write_bytes(b"value = 2\n")

    def _record(self, root: Path, passed: bool = True, coded: bool = True) -> VerdictRecord:
        code: Optional[str] = CodeFingerprint(root).digest(FILES) if coded else None
        status = CheckStatus.PASSED if passed else CheckStatus.FAILED
        checks: List[VerdictCheck] = [VerdictCheck(name="lint", status=status, exit_code=0 if passed else 1)]
        return VerdictRecord(ticket=TICKET, passed=passed, checks=checks, code=code, files=FILES)

    def _written(self, tmp_path: Path, passed: bool = True, coded: bool = True) -> VerdictFile:
        self._write_code(tmp_path)
        file = a_file(tmp_path)
        file.write(self._record(tmp_path, passed, coded))
        return file

    def _change_one_byte(self, root: Path) -> None:
        (root / "src" / "a.py").write_bytes(b"value = 3\r\n")

    def test_a_passed_record_of_unchanged_code_is_read_back_passed(self, tmp_path: Path) -> None:
        file = self._written(tmp_path)

        record = file.read()

        assert record.passed is True
        assert file.changed(record) is False

    @pytest.mark.parametrize("change", ["byte", "newline", "added", "removed"])
    def test_a_passed_record_is_void_once_its_code_changes(self, tmp_path: Path, change: str) -> None:
        file = self._written(tmp_path)
        on_disk = file.path.read_bytes()

        match change:
            case "byte":
                self._change_one_byte(tmp_path)
            case "newline":
                (tmp_path / "src" / "a.py").write_bytes(b"value = 1\n")
            case "added":
                (tmp_path / "src" / "pkg" / "c.py").write_bytes(b"")
            case _:
                (tmp_path / "src" / "pkg" / "b.py").unlink()
        record = file.read()

        assert record.passed is False
        assert file.changed(record) is True
        assert file.path.read_bytes() == on_disk

    def test_a_record_without_a_code_is_never_voided(self, tmp_path: Path) -> None:
        file = self._written(tmp_path, coded=False)

        self._change_one_byte(tmp_path)
        record = file.read()

        assert record.passed is True
        assert file.changed(record) is False

    @pytest.mark.parametrize("edited", [False, True], ids=["unchanged-code", "changed-code"])
    def test_a_failed_record_stays_failed(self, tmp_path: Path, edited: bool) -> None:
        file = self._written(tmp_path, passed=False)

        if edited:
            self._change_one_byte(tmp_path)
        record = file.read()

        assert record.passed is False
        assert file.changed(record) is edited

    def test_the_root_is_the_parent_of_the_git_directory_by_default(self, tmp_path: Path) -> None:
        assert VerdictFile(tmp_path / ".git", TICKET).root == tmp_path

    def test_the_code_is_read_from_the_given_root(self, tmp_path: Path) -> None:
        checkout = tmp_path / "checkout"
        self._write_code(checkout)
        file = VerdictFile(tmp_path / "main" / ".git", TICKET, root=checkout)
        file.write(self._record(checkout))

        assert file.root == checkout
        assert file.read().passed is True
        self._change_one_byte(checkout)
        assert file.read().passed is False
