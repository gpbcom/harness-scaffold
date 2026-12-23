from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.module.ticket.finish.exception import SETicketFinishPushFailed
from tests.module.ticket.finish.finish.helpers import BRANCH, a_finish, a_project, a_stand_in, events, origin_of
from tests.module.ticket.run.helpers import git


class TestTicketFinishRepeat:
    def test_a_second_run_on_a_finished_ticket_changes_nothing(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        host = a_stand_in(root, config)
        asyncio.run(a_finish(root, host).execute())
        sha = git(root, "rev-parse", BRANCH)
        before = events(root)
        asyncio.run(a_finish(root, host).execute())
        assert git(root, "rev-parse", BRANCH) == sha
        assert events(root) == before
        assert len(host.opened) == 1

    def test_a_failed_push_leaves_the_commit_and_the_next_run_pushes_that_commit(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        host = a_stand_in(root, config, push_failures=2)
        with pytest.raises(SETicketFinishPushFailed):
            asyncio.run(a_finish(root, host).execute())
        sha = git(root, "rev-parse", BRANCH)
        assert git(root, "rev-list", "--count", "origin/develop.." + BRANCH) == "1"
        assert git(root, "ls-remote", "origin", BRANCH) == ""
        second = a_finish(root, host)
        asyncio.run(second.execute())
        assert git(root, "rev-parse", BRANCH) == sha
        assert git(origin_of(root), "rev-parse", BRANCH) == sha
        assert git(root, "rev-list", "--count", "origin/develop.." + BRANCH) == "1"
        assert second.commit == sha
