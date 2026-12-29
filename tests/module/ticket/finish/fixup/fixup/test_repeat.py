from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.lock.exception import SELockTimeoutError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.finish.exception import SETicketFinishPushFailed
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.finish.fixup.fixup import TicketFixup
from tests.module.ticket.finish.finish.helpers import BRANCH, GENERATED, committed_files, events
from tests.module.ticket.finish.fixup.fixup.helpers import (
    FIXED,
    MESSAGE,
    a_finished,
    a_fixup,
    heads,
    push_from_clone,
    write_fix,
)
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.run.helpers import TICKET, git


class TestTicketFixupRepeat:
    def _commits(self, root: Path) -> str:
        return git(root, "rev-list", "--count", "origin/develop.." + BRANCH)

    def test_a_failed_push_keeps_the_commit_and_the_next_run_pushes_that_commit(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        first = heads(root)["origin"]
        write_fix(root)
        host.push_failures = 2
        with pytest.raises(SETicketFinishPushFailed):
            asyncio.run(a_fixup(root, host).execute())
        sha = heads(root)["local"]
        assert sha != first
        assert heads(root)["origin"] == first
        assert self._commits(root) == "2"
        second = a_fixup(root, host)
        asyncio.run(second.execute())
        assert heads(root) == {"local": sha, "origin": sha}
        assert self._commits(root) == "2"
        assert second.commit == sha
        assert second.pushed is True
        assert second.exit_code == ExitCode.SUCCESS

    def test_a_run_after_a_success_pushes_nothing(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        asyncio.run(a_fixup(root, host).execute())
        before = heads(root)
        pushes = len(host.pushes)
        recorded = events(root)
        capsys.readouterr()
        second = a_fixup(root, host)
        asyncio.run(second.execute())
        out = " ".join(capsys.readouterr().out.split())
        assert TicketFixup.NOTHING_LINE.format(ticket=TICKET, commit=before["local"]) in out
        assert heads(root) == before
        assert len(host.pushes) == pushes
        assert events(root) == recorded
        assert second.pushed is False
        assert second.exit_code == ExitCode.SUCCESS

    def test_a_conflict_with_develop_is_merged_in_below_the_fix_up_without_a_force_push(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path, extra_files=[GENERATED])
        first = heads(root)["origin"]
        develop = push_from_clone(root, "develop", {GENERATED: "developed\n"})
        write_fix(root, GENERATED, "developed\n")
        write_fix(root)
        mergeable = StandInMergeable([MergeableFile(pattern=GENERATED, kind=MergeKind.GENERATED)])
        fixup = a_fixup(root, host, mergeable=mergeable)
        asyncio.run(fixup.execute())
        sha = heads(root)["origin"]
        merge = git(root, "rev-parse", f"{BRANCH}~1")
        assert heads(root)["local"] == sha
        assert git(root, "log", "-1", "--format=%s", BRANCH) == MESSAGE
        assert committed_files(root, BRANCH) == [FIXED]
        assert fixup.commit == sha
        assert fixup.merge_commit == merge
        assert set(git(root, "log", "-1", "--format=%P", merge).split()) == {first, develop}
        assert git(root, "show", f"{BRANCH}:{GENERATED}") == "developed"
        assert git(root, "merge-base", first, sha) == first
        assert fixup.exit_code == ExitCode.SUCCESS

    def test_a_finish_lock_held_elsewhere_times_out_and_commits_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        before = heads(root)
        pushes = len(host.pushes)
        monkeypatch.setattr(TicketFinish, "LOCK_TIMEOUT_S", 0.2)
        lock = FileLock(root / ".git" / TicketFinish.FINISH_LOCK)
        assert lock.try_acquire()
        try:
            with pytest.raises(SELockTimeoutError):
                asyncio.run(a_fixup(root, host).execute())
        finally:
            lock.release()
        assert heads(root) == before
        assert len(host.pushes) == pushes
