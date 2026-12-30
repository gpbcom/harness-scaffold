from __future__ import annotations

# Standard library imports
import logging
import os
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable
from hscaffold.engine.orchestrator.run.progress.entry.entry import ProgressEntryReader


def warnings_of(caplog: pytest.LogCaptureFixture) -> List[str]:
    return [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]


class TestProgressEntryReader:
    def test_read_returns_the_value_of_the_reader(self, caplog: pytest.LogCaptureFixture) -> None:
        assert ProgressEntryReader().read("journal.json", lambda: 42) == 42
        assert warnings_of(caplog) == []

    @pytest.mark.parametrize(
        "failure",
        [
            FileNotFoundError("gone"),
            NotADirectoryError("a file now"),
            PermissionError("locked"),
            SEJournalUnreadable("The journal cannot be read.", "Run the ticket again."),
        ],
        ids=lambda failure: type(failure).__name__,
    )
    def test_an_entry_that_changed_is_left_out_with_a_warning_that_names_it(
        self, failure: Exception, caplog: pytest.LogCaptureFixture
    ) -> None:
        def reader() -> str:
            raise failure

        assert ProgressEntryReader().read("worktree wf-1", reader) is None
        assert warnings_of(caplog) == [
            f"Left out worktree wf-1: it changed while the report read it ({type(failure).__name__})."
        ]

    def test_another_exception_of_the_reader_propagates(self) -> None:
        def reader() -> str:
            raise ValueError("a bug")

        with pytest.raises(ValueError, match="a bug"):
            ProgressEntryReader().read("journal.json", reader)

    def test_folders_are_the_sub_folders_sorted_without_the_files(self, tmp_path: Path) -> None:
        for name in ("c", "a", "b"):
            (tmp_path / name).mkdir()
        (tmp_path / "d.txt").write_bytes(b"a file")

        assert ProgressEntryReader().folders(tmp_path) == [tmp_path / "a", tmp_path / "b", tmp_path / "c"]

    def test_the_folders_of_a_gone_folder_are_none_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        assert ProgressEntryReader().folders(tmp_path / "gone") == []
        assert len(warnings_of(caplog)) == 1

    def test_a_worktree_removed_between_two_reads_is_left_out_of_the_second(self, tmp_path: Path) -> None:
        worktree = tmp_path / "wf-1"
        (worktree / "src").mkdir(parents=True)
        entries = ProgressEntryReader()

        assert entries.folders(tmp_path) == [worktree]
        assert entries.read("wf-1", lambda: os.listdir(worktree)) == ["src"]

        shutil.rmtree(worktree)

        assert entries.read("wf-1", lambda: os.listdir(worktree)) is None
        assert entries.folders(worktree) == []
        assert entries.folders(tmp_path) == []

    def test_text_is_read_as_utf_8(self, tmp_path: Path) -> None:
        path = tmp_path / "agent.log"
        path.write_bytes("Initialisé, ✅".encode())

        assert ProgressEntryReader().text(path) == "Initialisé, ✅"

    def test_the_text_of_a_removed_file_is_none_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        path = tmp_path / "agent.log"
        path.write_bytes(b"working")
        path.unlink()

        assert ProgressEntryReader().text(path) is None
        assert len(warnings_of(caplog)) == 1

    def test_the_modification_time_is_a_utc_datetime(self, tmp_path: Path) -> None:
        path = tmp_path / "agent.log"
        path.write_bytes(b"working")
        moment = datetime(2026, 1, 15, 12, 30, tzinfo=UTC)
        os.utime(path, (moment.timestamp(), moment.timestamp()))

        modified_at = ProgressEntryReader().modified_at(path)

        assert modified_at == moment
        assert modified_at is not None
        assert modified_at.utcoffset() == timedelta(0)

    def test_the_modification_time_of_a_removed_file_is_none_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        assert ProgressEntryReader().modified_at(tmp_path / "gone.log") is None
        assert len(warnings_of(caplog)) == 1
