from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.finish.fixup.fixup import TicketFixup
from hscaffold.module.ticket.group.checkout.checkout import TicketCheckout
from tests.module.ticket.finish.finish.helpers import BRANCH, committed_files, events
from tests.module.ticket.finish.fixup.fixup.helpers import (
    FIXED,
    FIXED_TEXT,
    MESSAGE,
    SUBJECT,
    a_finished,
    a_fixup,
    heads,
    write_fix,
)
from tests.module.ticket.run.helpers import TICKET, git


class TestTicketFixup:
    def test_a_fix_in_one_test_file_is_one_more_commit_of_that_file_pushed(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        first = heads(root)["local"]
        write_fix(root)
        asyncio.run(a_fixup(root, host).execute())
        sha = heads(root)["local"]
        assert git(root, "rev-parse", f"{BRANCH}~1") == first
        assert git(root, "log", "-1", "--format=%s", BRANCH) == MESSAGE
        assert committed_files(root, BRANCH) == [FIXED]
        assert git(root, "show", f"{BRANCH}:{FIXED}") == FIXED_TEXT.strip()
        assert heads(root)["origin"] == sha

    def test_the_progress_file_holds_the_fix_up_event_once(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        asyncio.run(a_fixup(root, host).execute())
        event = TicketFixup.EVENT.format(subject=SUBJECT, head=heads(root)["local"])
        assert events(root).count(event) == 1

    def test_the_console_prints_the_old_and_new_head_and_the_pull_request(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root, _, host = a_finished(tmp_path)
        old = heads(root)["origin"]
        write_fix(root)
        capsys.readouterr()
        fixup = a_fixup(root, host)
        asyncio.run(fixup.execute())
        out = " ".join(capsys.readouterr().out.split())
        new = heads(root)["origin"]
        assert TicketFixup.PUSHED_LINE.format(ticket=TICKET, commit=new, branch=BRANCH, old=old, new=new) in out
        url = host.requests[BRANCH].address
        assert TicketFixup.PULL_REQUEST_LINE.format(ticket=TICKET, url=url) in out

    def test_the_result_is_kept_on_the_fix_up(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        old = heads(root)["origin"]
        write_fix(root)
        fixup = a_fixup(root, host)
        asyncio.run(fixup.execute())
        new = heads(root)["origin"]
        assert fixup.branch == BRANCH
        assert fixup.old_head == old
        assert fixup.new_head == new
        assert fixup.commit == new
        assert fixup.merge_commit is None
        assert fixup.pushed is True
        assert fixup.pull_request == host.requests[BRANCH]
        assert fixup.exit_code == ExitCode.SUCCESS

    def test_a_ticket_in_its_own_worktree_is_fixed_there_from_the_main_checkout(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        first = heads(root)["local"]
        worktree = TicketCheckout(root, TICKET, "develop").path()
        git(root, "worktree", "add", "-q", str(worktree), BRANCH)
        write_fix(worktree)
        main_head = git(root, "rev-parse", "HEAD")
        main_text = (root / FIXED).read_text(encoding="utf-8")
        fixup = a_fixup(root, host)
        asyncio.run(fixup.execute())
        assert fixup.checkout == worktree.resolve()
        assert fixup.branch == BRANCH
        assert git(root, "rev-parse", f"{BRANCH}~1") == first
        assert committed_files(root, BRANCH) == [FIXED]
        assert git(worktree, "rev-parse", "HEAD") == heads(root)["origin"]
        assert git(worktree, "diff", "HEAD", "--name-only", "--", FIXED) == ""
        assert git(root, "rev-parse", "HEAD") == main_head
        assert (root / FIXED).read_text(encoding="utf-8") == main_text

    def test_a_dry_run_commits_and_pushes_nothing(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root, _, host = a_finished(tmp_path)
        before = heads(root)
        pushes = len(host.pushes)
        recorded = [event for event in events(root) if event.startswith("Fix-up")]
        write_fix(root)
        capsys.readouterr()
        fixup = a_fixup(root, host, dry_run=True)
        asyncio.run(fixup.execute())
        out = " ".join(capsys.readouterr().out.split())
        assert heads(root) == before
        assert len(host.pushes) == pushes
        assert [event for event in events(root) if event.startswith("Fix-up")] == recorded
        assert fixup.commit is None
        assert fixup.pushed is False
        assert fixup.exit_code == ExitCode.SUCCESS
        assert f"{TICKET}: dry run, nothing committed:" in out
        assert FIXED in out
        assert MESSAGE in out
