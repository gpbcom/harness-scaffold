from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.file.lock.exception import SELockTimeoutError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.finish.exception import SETicketFinishCheckFailed
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.done.check.fixed_pack_set import FixedPackSet
from tests.module.ticket.done.check.stand_in_pack import StandInPack
from tests.module.ticket.finish.finish.helpers import BRANCH, a_project, a_stand_in, committed_files, events
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import TICKET, a_console, git


class TestTicketFinishCheck:
    def _finish(self, root: Path, config: HarnessConfig, host: StandInHost) -> TicketFinish:
        packs = FixedPackSet([StandInPack()])
        return TicketFinish(root, TICKET, a_console(), host, StandInMergeable([]), packs=packs)

    def _nothing_published(self, root: Path, host: StandInHost, head: str) -> None:
        assert git(root, "branch", "--list", BRANCH) == ""
        assert git(root, "rev-parse", "HEAD") == head
        assert host.pushes == []
        assert host.opened == []

    def test_an_approved_push_runs_the_done_check_and_then_commits(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        finish = self._finish(root, config, a_stand_in(root, config))

        asyncio.run(finish.execute())

        assert VerdictFile(root / ".git", TICKET).exists()
        assert any(event.startswith("Done check:") for event in events(root))
        assert finish.report is not None
        assert finish.report.passed
        assert "python-lint" in [verdict.name for verdict in finish.report.verdicts]
        assert "src/new.py" in committed_files(root, BRANCH)
        assert FileLock(root / ".git" / TicketFinish.FINISH_LOCK).try_acquire()

    def test_code_that_fails_the_check_since_the_last_pass_commits_and_pushes_nothing(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        earlier = DoneCheck(root, a_console(), FixedPackSet([StandInPack()]))
        assert asyncio.run(earlier.check(TICKET)).passed
        (root / "src" / "new.py").write_text("NEW = 2\n# planted error\n", encoding="utf-8")
        head = git(root, "rev-parse", "HEAD")
        host = a_stand_in(root, config)
        finish = self._finish(root, config, host)

        with pytest.raises(SETicketFinishCheckFailed):
            asyncio.run(finish.execute())

        assert finish.report is not None
        assert not finish.report.passed
        self._nothing_published(root, host, head)

    def test_a_second_run_once_the_commit_exists_runs_no_check(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        host = a_stand_in(root, config)
        asyncio.run(self._finish(root, config, host).execute())
        verdict = VerdictFile(root / ".git", TICKET).path
        verdict.unlink()
        before = events(root)
        second = self._finish(root, config, host)

        asyncio.run(second.execute())

        assert second.report is None
        assert not verdict.exists()
        assert events(root) == before

    def test_a_finish_lock_held_by_another_stops_the_commit_and_the_push(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root, config = a_project(tmp_path)
        head = git(root, "rev-parse", "HEAD")
        host = a_stand_in(root, config)
        finish = self._finish(root, config, host)
        monkeypatch.setattr(TicketFinish, "LOCK_TIMEOUT_S", 0.2)
        held = FileLock(root / ".git" / TicketFinish.FINISH_LOCK)
        assert held.try_acquire()

        try:
            with pytest.raises(SELockTimeoutError):
                asyncio.run(finish.execute())
        finally:
            held.release()

        assert finish.report is not None
        assert finish.report.passed
        self._nothing_published(root, host, head)
