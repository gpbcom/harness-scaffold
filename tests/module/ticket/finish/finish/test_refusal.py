from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.module.ticket.finish.exception import SETicketFinishBranchRefused, SETicketFinishNoChange
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting, SETicketPushRefused
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.module.ticket.finish.finish.helpers import BRANCH, a_finish, a_project, a_stand_in
from tests.module.ticket.run.helpers import TICKET, a_console, git


class TestTicketFinishRefusal:
    def _nothing_committed(self, root: Path, head: str) -> None:
        assert git(root, "branch", "--list", BRANCH) == ""
        assert git(root, "rev-parse", "HEAD") == head

    def test_a_push_line_awaiting_the_review_is_refused_and_commits_nothing(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        head = git(root, "rev-parse", "HEAD")
        plan = TicketPlanFile(root / "docs" / "tickets" / TICKET)
        plan.write_push(plan.push_awaiting_line())
        with pytest.raises(SETicketPushAwaiting):
            asyncio.run(a_finish(root, a_stand_in(root, config)).execute())
        self._nothing_committed(root, head)

    def test_an_approval_read_in_an_agents_process_is_refused(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        head = git(root, "rev-parse", "HEAD")
        console = a_console({PushApprovalGate.AGENT_VARIABLE: "1"})
        with pytest.raises(SETicketPushRefused):
            asyncio.run(a_finish(root, a_stand_in(root, config), console).execute())
        self._nothing_committed(root, head)

    def test_a_work_branch_that_is_the_development_branch_is_refused(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path, development_branch=BRANCH)
        head = git(root, "rev-parse", "HEAD")
        with pytest.raises(SETicketFinishBranchRefused):
            asyncio.run(a_finish(root, a_stand_in(root, config)).execute())
        self._nothing_committed(root, head)

    def test_the_plain_host_refuses_an_agent_to_merge_a_pull_request(self, tmp_path: Path) -> None:
        root, _ = a_project(tmp_path, host="plain")
        finish = a_finish(root, None)
        asyncio.run(finish.initialize())
        assert finish.host is not None
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(finish.host.merge_pull_request(1))

    def test_a_ticket_with_nothing_changed_and_no_commit_is_refused(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path, changed=False)
        head = git(root, "rev-parse", "HEAD")
        with pytest.raises(SETicketFinishNoChange):
            asyncio.run(a_finish(root, a_stand_in(root, config)).execute())
        self._nothing_committed(root, head)
