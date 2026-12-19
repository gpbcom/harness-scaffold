from __future__ import annotations

import io
import json
import logging
import os
import re
import socket
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple, Union

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.rule.status.board.board import BoardCountFile
from hscaffold.module.rule.status.line import StatusLine


class TestStatusLine:
    ANSI: ClassVar[Pattern[str]] = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
    PLAN: ClassVar[List[Dict[str, JsonValue]]] = [
        {"id": "K01", "title": "One", "brief": "Build K01."},
        {"id": "K02", "title": "Two", "brief": "Build K02."},
    ]

    @pytest.fixture(autouse=True)
    def no_network(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def refuse(sock: socket.socket, address: Union[str, bytes, Tuple[str, int]]) -> None:
            raise AssertionError(f"The status line opened a connection to {address!r}.")

        monkeypatch.setattr(socket.socket, "connect", refuse)
        monkeypatch.setattr(socket.socket, "connect_ex", refuse)

    @pytest.fixture(autouse=True)
    def isolated_git(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        for name in list(os.environ):
            if name.startswith("GIT_"):
                monkeypatch.delenv(name)
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)

    def _git(self, folder: Path, *arguments: str) -> str:
        done = subprocess.run(
            [
                "git",
                "-c",
                "user.name=Tester",
                "-c",
                "user.email=tester@example.com",
                "-c",
                "commit.gpgsign=false",
                *arguments,
            ],
            cwd=folder,
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout.strip()

    def _repository(self, tmp_path: Path, branch: str = "main") -> Path:
        root = tmp_path / "repository"
        root.mkdir()
        self._git(root, "init", "-b", branch)
        (root / "file.txt").write_text("one\n", encoding="utf-8")
        self._git(root, "add", "file.txt")
        self._git(root, "commit", "-m", "First commit")
        return root

    def _outside(self, tmp_path: Path) -> Path:
        folder = tmp_path / "outside"
        folder.mkdir()
        return folder

    def _plain(self) -> TerminalConsole:
        probe = ModeProbe(environment={"TERM": "xterm-256color"}, stdout=io.StringIO(), stdin=io.StringIO(), plain=True)
        return TerminalConsole(probe=probe)

    def _rich(self, monkeypatch: pytest.MonkeyPatch) -> TerminalConsole:
        stdout = io.StringIO()
        stdin = io.StringIO()
        monkeypatch.setattr(stdout, "isatty", lambda: True)
        monkeypatch.setattr(stdin, "isatty", lambda: True)
        probe = ModeProbe(environment={"TERM": "xterm-256color", "COLUMNS": "200"}, stdout=stdout, stdin=stdin)
        return TerminalConsole(probe=probe)

    def _out(self, console: TerminalConsole) -> str:
        stream = console.probe.out_stream()
        assert isinstance(stream, io.StringIO)
        return stream.getvalue()

    def _draw(self, cwd: Path, console: Optional[TerminalConsole] = None) -> Tuple[ExitCode, str]:
        console = console if console else self._plain()
        code = StatusLine(console=console).draw(cwd)
        return code, self._out(console)

    def _line(self, cwd: Path) -> str:
        code, out = self._draw(cwd)
        assert code == ExitCode.SUCCESS
        assert out.endswith("\n")
        return out[:-1]

    def _start(self, git_dir: Path, ticket: str, handed_off: bool = False) -> None:
        recorder = JournalRecorder(git_dir, ticket)
        recorder.begin(["src/a.py"], self.PLAN)
        recorder.task_started("K01")
        if handed_off:
            recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="K01.patch")

    def _finish(self, git_dir: Path, ticket: str) -> None:
        recorder = JournalRecorder(git_dir, ticket)
        recorder.begin(["src/a.py"], self.PLAN)
        for task_id in ("K01", "K02"):
            recorder.task_started(task_id)
            recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff=f"{task_id}.patch")
            recorder.task_integrated(task_id)

    def _cache(self, git_dir: Path, columns: List[str], kind: str = "ticket", others: bool = False) -> None:
        path = git_dir / BoardCountFile.RELATIVE_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        items = [{"kind": kind, "column": column} for column in columns]
        if others:
            items += [{"kind": "phase", "column": "running"}, {"kind": "epic", "column": "ready"}]
        path.write_text(json.dumps({"items": items}), encoding="utf-8")

    def _segments(self, line: str) -> List[str]:
        return line.split("  ")

    def test_the_branch_of_a_real_repository_is_drawn(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, "feature/status")
        assert self._segments(self._line(root))[0] == "branch feature/status"

    def test_the_branch_is_drawn_from_a_sub_folder_of_the_repository(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        folder = root / "src" / "deep"
        folder.mkdir(parents=True)
        assert self._segments(self._line(folder))[0] == "branch main"

    def test_a_detached_head_is_drawn_as_branch_detached(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._git(root, "checkout", "--detach")
        assert self._segments(self._line(root))[0] == "branch detached"

    def test_a_folder_outside_git_is_drawn_as_branch_none(self, tmp_path: Path) -> None:
        assert self._segments(self._line(self._outside(tmp_path)))[0] == "branch none"

    def test_a_folder_outside_git_draws_no_ticket_and_an_unknown_board(self, tmp_path: Path) -> None:
        assert self._line(self._outside(tmp_path)) == "branch none  running none  board unknown"

    def test_a_folder_that_does_not_exist_is_drawn_as_branch_none_and_exits_zero(self, tmp_path: Path) -> None:
        code, out = self._draw(tmp_path / "missing")
        assert code == ExitCode.SUCCESS
        assert out.startswith("branch none")

    def test_a_repository_with_no_journal_and_no_cache_has_no_ticket_and_an_unknown_board(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        assert self._line(root) == "branch main  running none  board unknown"

    def test_two_running_tickets_are_drawn_sorted_and_the_finished_one_is_left_out(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        git_dir = root / ".git"
        self._start(git_dir, "T9.20")
        self._start(git_dir, "T9.03", handed_off=True)
        self._finish(git_dir, "T9.01")
        assert self._segments(self._line(root))[1] == "running T9.03, T9.20"

    def test_a_ticket_whose_tasks_are_all_pending_is_not_running(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        JournalRecorder(root / ".git", "T9.05").begin(["src/a.py"], self.PLAN)
        assert self._segments(self._line(root))[1] == "running none"

    def test_a_ticket_whose_task_is_blocked_is_not_running(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        recorder = JournalRecorder(root / ".git", "T9.06")
        recorder.begin(["src/a.py"], self.PLAN)
        recorder.task_started("K01")
        recorder.task_ended("K01", JournalTaskState.BLOCKED)
        assert self._segments(self._line(root))[1] == "running none"

    def test_a_damaged_journal_is_skipped_with_a_warning_and_the_others_are_drawn(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self._repository(tmp_path)
        git_dir = root / ".git"
        self._start(git_dir, "T9.02")
        damaged = JournalRecorder(git_dir, "T9.01").location()
        damaged.parent.mkdir(parents=True)
        damaged.write_text("{not json", encoding="utf-8")
        with caplog.at_level(logging.WARNING):
            code, out = self._draw(root)
        assert code == ExitCode.SUCCESS
        assert out == "branch main  running T9.02  board unknown\n"
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_journal_that_holds_another_ticket_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self._repository(tmp_path)
        git_dir = root / ".git"
        self._start(git_dir, "T9.02")
        copy = JournalRecorder(git_dir, "T9.07").location()
        copy.parent.mkdir(parents=True)
        copy.write_text(JournalRecorder(git_dir, "T9.02").location().read_text(encoding="utf-8"), encoding="utf-8")
        with caplog.at_level(logging.WARNING):
            line = self._line(root)
        assert self._segments(line)[1] == "running T9.02"
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_counts_of_a_cache_with_epics_phases_and_tickets_are_drawn_without_the_zeros(
        self, tmp_path: Path
    ) -> None:
        root = self._repository(tmp_path)
        self._cache(root / ".git", ["backlog", "backlog", "backlog", "in-review", "done", "done"], others=True)
        assert self._segments(self._line(root))[2] == "board backlog 3, in-review 1, done 2"

    def test_the_states_are_drawn_in_the_fixed_order(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._cache(root / ".git", ["done", "running", "planned", "ready", "backlog", "in-review"])
        expected = "board backlog 1, ready 1, planned 1, running 1, in-review 1, done 1"
        assert self._segments(self._line(root))[2] == expected

    def test_a_board_with_no_ticket_is_drawn_as_empty(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._cache(root / ".git", [])
        assert self._segments(self._line(root))[2] == "board empty"

    def test_a_board_with_only_epics_is_drawn_as_empty(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._cache(root / ".git", ["running", "done"], kind="epic")
        assert self._segments(self._line(root))[2] == "board empty"

    def test_a_damaged_cache_is_drawn_as_unknown_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self._repository(tmp_path)
        path = root / ".git" / BoardCountFile.RELATIVE_PATH
        path.parent.mkdir(parents=True)
        path.write_text("{not json", encoding="utf-8")
        with caplog.at_level(logging.WARNING):
            code, out = self._draw(root)
        assert code == ExitCode.SUCCESS
        assert out == "branch main  running none  board unknown\n"
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_state_is_read_from_a_linked_worktree(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        linked = tmp_path / "linked"
        self._git(root, "worktree", "add", "-b", "feature/linked", str(linked))
        self._start(root / ".git", "T9.08")
        self._cache(root / ".git", ["ready", "ready"])
        assert self._line(linked) == "branch feature/linked  running T9.08  board ready 2"

    def test_the_line_is_exactly_one_line(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._start(root / ".git", "T9.01")
        self._cache(root / ".git", ["backlog", "done"])
        _, out = self._draw(root)
        assert out.count("\n") == 1
        assert out.endswith("\n")

    def test_the_three_segments_are_joined_by_two_spaces(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._start(root / ".git", "T9.01")
        self._cache(root / ".git", ["backlog"])
        assert self._line(root) == "branch main  running T9.01  board backlog 1"

    def test_plain_output_holds_ascii_only(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._start(root / ".git", "T9.01")
        self._cache(root / ".git", ["backlog", "done"])
        _, out = self._draw(root)
        assert out.isascii()
        assert "\x1b" not in out

    def test_rich_output_holds_one_icon_before_each_segment_and_the_same_words(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._repository(tmp_path)
        self._start(root / ".git", "T9.01")
        self._cache(root / ".git", ["backlog", "done"])
        plain = self._line(root)
        console = self._rich(monkeypatch)
        assert not console.probe.is_plain()
        code, out = self._draw(root, console)
        assert code == ExitCode.SUCCESS
        text = self.ANSI.sub("", out)
        assert text.count("\n") == 1
        assert not text.isascii()
        words = " ".join(re.sub(r"[^\x00-\x7f]", "", text).split())
        assert words == " ".join(plain.split())
        for word in ("branch", "running", "board"):
            before = text[: text.index(word)].rstrip()
            assert before
            assert not before[-1].isascii()

    @pytest.mark.parametrize("where", ["repository", "outside", "missing"])
    def test_the_exit_code_is_always_zero(self, tmp_path: Path, where: str) -> None:
        folders = {
            "repository": self._repository(tmp_path),
            "outside": self._outside(tmp_path),
            "missing": tmp_path / "missing",
        }
        code, _ = self._draw(folders[where])
        assert code == ExitCode.SUCCESS
        assert int(code) == 0

    def test_the_exit_code_is_zero_when_git_cannot_run(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PATH", str(tmp_path / "no-git"))
        code, out = self._draw(self._outside(tmp_path))
        assert code == ExitCode.SUCCESS
        assert out.startswith("branch none")

    def test_the_default_console_is_built_when_none_is_given(self, tmp_path: Path) -> None:
        assert StatusLine().draw(self._outside(tmp_path)) == ExitCode.SUCCESS

    def test_drawing_twice_gives_the_same_line_and_writes_nothing_in_the_repository(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._start(root / ".git", "T9.01")
        before = sorted(str(path) for path in root.rglob("*"))
        first = self._line(root)
        second = self._line(root)
        assert first == second
        assert sorted(str(path) for path in root.rglob("*")) == before
