from __future__ import annotations

# Standard library imports
import hashlib
import json
import logging
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.run.journal.call.exception import (
    SECallJournalUnreadable,
    SECallJournalUnwritable,
)
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestCallJournal:
    WRITERS: ClassVar[int] = 2
    RECORDS_PER_WRITER: ClassVar[int] = 40
    TASK_LENGTH: ClassVar[int] = 20000
    SCRIPT: ClassVar[str] = (
        "import sys, time\n"
        "from pathlib import Path\n"
        "from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal\n"
        "from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord\n"
        "journal = CallJournal(Path(sys.argv[1]), home=Path(sys.argv[2]))\n"
        "record = CallRecord.model_validate_json(sys.argv[3])\n"
        "print('ready', flush=True)\n"
        "sys.stdin.readline()\n"
        "for _ in range(int(sys.argv[4])):\n"
        "    journal.append(record)\n"
    )

    def _record(self, task: str = "K05") -> CallRecord:
        return CallRecord(
            call=uuid.uuid4().hex,
            kind=AgentKind.PLANNER,
            task=task,
            ticket="T9.19",
            tool="claude-code",
            started=datetime(2026, 12, 30, 10, 0, tzinfo=UTC),
            ended=datetime(2026, 12, 30, 10, 1, tzinfo=UTC),
            attempts=1,
            waited_s=0.5,
            status=CallStatus.DONE,
            tokens=[CountEntry(key="a-model", count=12)],
            cost=0.25,
        )

    def _project(self, tmp_path: Path, name: str = "project", git: bool = True) -> Path:
        project = tmp_path / name
        project.mkdir()
        if git:
            (project / ".git").mkdir()
        return project

    def _home_path(self, home: Path, project: Path) -> Path:
        digest = hashlib.sha256(str(project.resolve()).encode("utf-8")).hexdigest()
        return home / ".hscaffold" / "calls" / f"{digest}.jsonl"

    def _writer(self, project: Path, home: Path, record: CallRecord, count: int) -> subprocess.Popen[str]:
        return subprocess.Popen(
            [sys.executable, "-c", self.SCRIPT, str(project), str(home), record.line(), str(count)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )

    def _ready(self, writer: subprocess.Popen[str]) -> None:
        assert writer.stdout is not None
        assert writer.stdout.readline().strip() == "ready"

    def _go(self, writer: subprocess.Popen[str]) -> None:
        assert writer.stdin is not None
        writer.stdin.write("go\n")
        writer.stdin.flush()

    def _stop(self, writer: subprocess.Popen[str]) -> None:
        writer.kill()
        writer.wait(timeout=30)
        for stream in (writer.stdin, writer.stdout):
            if stream is not None:
                stream.close()

    def test_the_path_is_in_the_git_folder_of_the_project(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        journal = CallJournal(project, home=tmp_path / "home")
        assert journal.path == project / ".git" / "hscaffold" / "calls.jsonl"

    @pytest.mark.parametrize("git_file", [False, True])
    def test_without_a_git_folder_the_path_is_under_the_home(self, tmp_path: Path, git_file: bool) -> None:
        project = self._project(tmp_path, git=False)
        if git_file:
            (project / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
        home = tmp_path / "home"
        assert CallJournal(project, home=home).path == self._home_path(home, project)

    def test_the_path_under_the_home_is_named_after_the_resolved_project(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, git=False)
        indirect = project / ".." / "project"
        home = tmp_path / "home"
        assert CallJournal(indirect, home=home).path == self._home_path(home, project)

    def test_the_home_is_the_users_when_none_is_given(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        project = self._project(tmp_path, git=False)
        assert CallJournal(project).path == self._home_path(home, project)

    @pytest.mark.parametrize("git", [True, False])
    def test_a_project_path_with_spaces_and_non_ascii_letters_works(self, tmp_path: Path, git: bool) -> None:
        project = self._project(tmp_path, name="dossier été où", git=git)
        journal = CallJournal(project, home=tmp_path / "home")
        record = self._record(task="tâche élémentaire")
        journal.append(record)
        assert journal.read() == [record]

    @pytest.mark.parametrize("git", [True, False])
    def test_append_makes_the_folders_and_adds_one_line_per_record(self, tmp_path: Path, git: bool) -> None:
        journal = CallJournal(self._project(tmp_path, git=git), home=tmp_path / "home")
        first = self._record(task="first")
        second = self._record(task="second")
        journal.append(first)
        assert journal.path.read_text(encoding="utf-8") == first.line() + "\n"
        journal.append(second)
        assert journal.path.read_text(encoding="utf-8") == f"{first.line()}\n{second.line()}\n"
        assert journal.read() == [first, second]

    def test_a_line_holds_only_the_fields_of_a_record(self, tmp_path: Path) -> None:
        journal = CallJournal(self._project(tmp_path), home=tmp_path / "home")
        journal.append(self._record())
        line = json.loads(journal.path.read_text(encoding="utf-8"))
        assert set(line) == {name.replace("_", "-") for name in CallRecord.model_fields}
        assert {"brief", "prompt", "answer"}.isdisjoint(line)

    def test_read_is_empty_when_there_is_no_file(self, tmp_path: Path) -> None:
        journal = CallJournal(self._project(tmp_path), home=tmp_path / "home")
        assert journal.read() == []

    def test_read_skips_the_empty_lines(self, tmp_path: Path) -> None:
        journal = CallJournal(self._project(tmp_path), home=tmp_path / "home")
        record = self._record()
        journal.path.parent.mkdir(parents=True)
        journal.path.write_text(f"\n{record.line()}\n\n", encoding="utf-8")
        assert journal.read() == [record]

    @pytest.mark.parametrize("broken", ["not json", "{}", '{"call": "0', "[1, 2]"])
    def test_a_broken_line_is_refused(self, tmp_path: Path, broken: str) -> None:
        journal = CallJournal(self._project(tmp_path), home=tmp_path / "home")
        journal.append(self._record())
        with journal.path.open("a", encoding="utf-8") as handle:
            handle.write(broken + "\n")
        with pytest.raises(SECallJournalUnreadable):
            journal.read()

    @pytest.mark.parametrize(("git", "blocked"), [(True, ".git/hscaffold"), (False, "../home/.hscaffold")])
    def test_a_file_where_the_folder_should_be_is_refused(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, git: bool, blocked: str
    ) -> None:
        project = self._project(tmp_path, git=git)
        (tmp_path / "home").mkdir()
        (project / blocked).write_text("x", encoding="utf-8")
        journal = CallJournal(project, home=tmp_path / "home")
        with caplog.at_level(logging.ERROR), pytest.raises(SECallJournalUnwritable) as caught:
            journal.append(self._record())
        assert caught.value.__cause__ is not None
        assert any(entry.levelno == logging.ERROR for entry in caplog.records)

    def test_a_lock_that_cannot_be_taken_is_refused(self, tmp_path: Path) -> None:
        journal = CallJournal(self._project(tmp_path), home=tmp_path / "home")
        Path(f"{journal.path}.lock").mkdir(parents=True)
        with pytest.raises(SECallJournalUnwritable):
            journal.append(self._record())
        assert not journal.path.exists()

    def test_append_releases_the_lock(self, tmp_path: Path) -> None:
        journal = CallJournal(self._project(tmp_path), home=tmp_path / "home")
        journal.append(self._record())
        lock = FileLock(Path(f"{journal.path}.lock"))
        try:
            assert lock.try_acquire() is True
        finally:
            lock.release()

    def test_append_waits_while_another_holds_the_lock(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        home = tmp_path / "home"
        journal = CallJournal(project, home=home)
        record = self._record()
        lock = FileLock(Path(f"{journal.path}.lock"))
        lock.acquire(30)
        writer = self._writer(project, home, record, 1)
        try:
            self._ready(writer)
            self._go(writer)
            time.sleep(1)
            assert writer.poll() is None
            assert journal.read() == []
            lock.release()
            assert writer.wait(timeout=60) == 0
            assert journal.read() == [record]
        finally:
            lock.release()
            self._stop(writer)

    def test_processes_appending_at_once_leave_only_whole_lines(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        home = tmp_path / "home"
        records = [self._record(task=str(number) * self.TASK_LENGTH) for number in range(self.WRITERS)]
        writers: List[subprocess.Popen[str]] = []
        try:
            for record in records:
                writers.append(self._writer(project, home, record, self.RECORDS_PER_WRITER))
            for writer in writers:
                self._ready(writer)
            for writer in writers:
                self._go(writer)
            assert [writer.wait(timeout=120) for writer in writers] == [0] * self.WRITERS
        finally:
            for writer in writers:
                self._stop(writer)
        read = CallJournal(project, home=home).read()
        assert len(read) == self.WRITERS * self.RECORDS_PER_WRITER
        assert [read.count(record) for record in records] == [self.RECORDS_PER_WRITER] * self.WRITERS
