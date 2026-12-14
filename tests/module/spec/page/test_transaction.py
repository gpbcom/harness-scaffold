from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.spec.exception import SESpecPageUnwritable
from hscaffold.module.spec.page.transaction import SpecWriteTransaction


class TestSpecWriteTransaction:
    def _files(self, root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def test_three_files_are_written_two_new_and_one_replaced(self, tmp_path: Path) -> None:
        old = tmp_path / "old.md"
        old.write_bytes(b"before\n")

        SpecWriteTransaction().write(
            {tmp_path / "new-a.md": "a\r\nb\r\n", old: "after\n", tmp_path / "new-b.md": "é\n"}
        )

        assert self._files(tmp_path) == {
            "new-a.md": b"a\r\nb\r\n",
            "old.md": b"after\n",
            "new-b.md": "é\n".encode(),
        }

    def test_a_failing_target_puts_every_file_back_and_leaves_nothing(self, tmp_path: Path) -> None:
        old = tmp_path / "old.md"
        old.write_bytes(b"before\n")
        (tmp_path / "blocked.md").mkdir()

        with pytest.raises(SESpecPageUnwritable):
            SpecWriteTransaction().write({tmp_path / "new.md": "new\n", old: "after\n", tmp_path / "blocked.md": "x\n"})

        assert self._files(tmp_path) == {"old.md": b"before\n"}
        assert not list(tmp_path.glob("*.hscaffold-tmp"))
        assert (tmp_path / "blocked.md").is_dir()

    def test_the_failure_names_the_path_and_the_error_type(self, tmp_path: Path) -> None:
        (tmp_path / "blocked.md").mkdir()

        with pytest.raises(SESpecPageUnwritable) as caught:
            SpecWriteTransaction().write({tmp_path / "blocked.md": "x\n"})

        assert "blocked.md" in caught.value.cause
        assert "Error" in caught.value.cause

    def test_a_missing_parent_folder_fails_and_creates_no_folder(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecPageUnwritable):
            SpecWriteTransaction().write({tmp_path / "ok.md": "ok\n", tmp_path / "missing" / "page.md": "x\n"})

        assert not (tmp_path / "missing").exists()
        assert self._files(tmp_path) == {}
