from __future__ import annotations

# Standard library imports
import asyncio
import logging
from datetime import date
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.module.ticket.schedule.history.history import MergeHistory
from tests.module.ticket.run.helpers import git
from tests.module.ticket.start.rule.rule.helpers import a_repository, commit, merge


class TestMergeHistory:
    def on(self, monkeypatch: pytest.MonkeyPatch, day: str) -> None:
        monkeypatch.setenv("GIT_COMMITTER_DATE", f"{day}T12:00:00+0000")

    def a_dated_repository(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        self.on(monkeypatch, "2026-03-01")
        return a_repository(root)

    def merged(self, root: Path, branch: str = "develop") -> MergedTickets:
        return asyncio.run(MergeHistory(root, branch).merged())

    def test_the_merged_tickets_are_listed_once_each_in_id_order(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        for ticket in ("T10.01", "T2.01", "T1.10", "T1.02"):
            merge(root, ticket)
        commit(root, "T1.02: répare la fusion")
        assert self.merged(root).tickets == ["T1.02", "T1.10", "T2.01", "T10.01"]

    def test_only_a_subject_that_starts_with_an_id_names_a_merged_ticket(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        commit(root, "fix T1.05: a typo")
        commit(root, "Merge feature/T1.06 into develop")
        merge(root, "T1.01")
        assert self.merged(root).tickets == ["T1.01"]

    def test_a_ticket_of_another_branch_is_not_merged(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        git(root, "checkout", "-q", "-b", "feature/T3.01")
        commit(root, "T3.01: work in progress")
        git(root, "checkout", "-q", "develop")
        assert self.merged(root).tickets == []

    def test_the_day_is_that_of_the_newest_commit_naming_a_merged_ticket(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        self.on(monkeypatch, "2026-03-05")
        merge(root, "T1.01")
        self.on(monkeypatch, "2026-03-09")
        merge(root, "T1.02")
        self.on(monkeypatch, "2026-03-20")
        commit(root, "chore: tidy")
        history = self.merged(root)
        assert history.as_of == date(2026, 3, 9)
        assert history.tickets == ["T1.01", "T1.02"]

    def test_with_no_ticket_merged_the_day_is_that_of_the_newest_commit(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        self.on(monkeypatch, "2026-03-07")
        commit(root, "chore: tidy")
        history = self.merged(root)
        assert history.tickets == []
        assert history.as_of == date(2026, 3, 7)

    def test_the_origin_branch_is_read_before_the_local_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        self.on(monkeypatch, "2026-03-05")
        merge(root, "T1.01")
        git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.on(monkeypatch, "2026-03-09")
        merge(root, "T1.02")
        history = self.merged(root)
        assert history.tickets == ["T1.01"]
        assert history.as_of == date(2026, 3, 5)

    def test_the_same_repository_gives_the_same_history(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = self.a_dated_repository(tmp_path / "repository", monkeypatch)
        merge(root, "T1.01")
        assert self.merged(root) == self.merged(root)

    @pytest.mark.parametrize("case", ["no-such-branch", "no-repository", "no-git"])
    def test_without_a_readable_branch_the_day_is_today_and_a_warning_is_logged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, case: str
    ) -> None:
        root = tmp_path / "repository"
        branch = "develop"
        git_process = GitProcess()
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
        if case == "no-repository":
            root.mkdir()
        else:
            self.a_dated_repository(root, monkeypatch)
            merge(root, "T1.01")
        if case == "no-such-branch":
            branch = "release"
        if case == "no-git":
            git_process = GitProcess("no-such-git-executable")
        before = date.today()
        with caplog.at_level(logging.WARNING):
            history = asyncio.run(MergeHistory(root, branch, git=git_process).merged())
        assert history.tickets == []
        assert history.as_of in {before, date.today()}
        assert any(record.levelno == logging.WARNING for record in caplog.records)
