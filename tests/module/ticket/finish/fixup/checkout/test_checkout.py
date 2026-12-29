from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.module.ticket.finish.exception import SETicketFinishPushFailed
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.finish.fixup.checkout.checkout import FixupCheckout
from hscaffold.module.ticket.finish.fixup.exception import SETicketFixupNotFinished, SETicketFixupRemoteMoved
from hscaffold.module.ticket.group.checkout.checkout import TicketCheckout
from tests.module.ticket.finish.finish.helpers import BRANCH, a_project, a_stand_in, origin_of
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import TICKET, a_console, git


class TestFixupCheckout:
    def _finished(self, tmp_path: Path, push_failures: int = 0) -> Tuple[Path, StandInHost]:
        root, config = a_project(tmp_path)
        host = a_stand_in(root, config, push_failures=push_failures)
        finish = TicketFinish(root, TICKET, a_console(), host, StandInMergeable([]))
        if push_failures:
            with pytest.raises(SETicketFinishPushFailed):
                asyncio.run(finish.execute())
        else:
            asyncio.run(finish.execute())
        return root, host

    def _checkout(self, root: Path, host: StandInHost) -> FixupCheckout:
        return FixupCheckout(root, TICKET, "develop", host)

    def _push_from_another_clone(self, root: Path, tmp_path: Path) -> str:
        other = tmp_path / "other"
        git(tmp_path, "clone", "-q", str(origin_of(root)), str(other))
        git(other, "config", "user.name", "Other Author")
        git(other, "config", "user.email", "other@example.com")
        git(other, "config", "commit.gpgsign", "false")
        git(other, "checkout", "-q", BRANCH)
        git(other, "commit", "-q", "--allow-empty", "-m", "Someone else's commit")
        git(other, "push", "-q", "origin", BRANCH)
        return git(other, "rev-parse", "HEAD")

    def test_the_branch_of_a_ticket_is_its_feature_branch(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        checkout = self._checkout(root, a_stand_in(root, config))
        assert checkout.branch() == BRANCH
        assert checkout.fetched is None

    def test_a_ticket_without_a_worktree_is_located_in_the_main_checkout(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        assert asyncio.run(self._checkout(root, host).locate()) == root
        assert not TicketCheckout(root, TICKET, "develop").path().exists()

    def test_a_ticket_with_its_own_worktree_is_located_there_from_the_main_checkout(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        path = TicketCheckout(root, TICKET, "develop").path()
        git(root, "worktree", "add", "-q", str(path), BRANCH)
        assert asyncio.run(self._checkout(root, host).locate()) == path

    def test_a_worktree_of_the_ticket_on_another_branch_is_not_used(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        path = TicketCheckout(root, TICKET, "develop").path()
        git(root, "worktree", "add", "-q", "-b", "other-work", str(path), BRANCH)
        assert asyncio.run(self._checkout(root, host).locate()) == root

    def test_a_finished_ticket_gives_its_open_pull_request_and_the_fetched_commit(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        checkout = self._checkout(root, host)
        request = asyncio.run(checkout.verify(root))
        assert request == host.requests[BRANCH]
        assert checkout.fetched == git(root, "rev-parse", f"origin/{BRANCH}")
        assert checkout.fetched == git(origin_of(root), "rev-parse", BRANCH)

    def test_a_local_branch_ahead_of_the_remote_one_is_accepted(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        pushed = git(root, "rev-parse", BRANCH)
        path = TicketCheckout(root, TICKET, "develop").path()
        git(root, "worktree", "add", "-q", str(path), BRANCH)
        git(path, "commit", "-q", "--allow-empty", "-m", "A kept fix-up")
        checkout = self._checkout(root, host)
        assert asyncio.run(checkout.verify(path)) == host.requests[BRANCH]
        assert checkout.fetched == pushed

    def test_a_ticket_that_was_never_finished_is_refused(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        checkout = self._checkout(root, a_stand_in(root, config))
        with pytest.raises(SETicketFixupNotFinished):
            asyncio.run(checkout.verify(root))

    def test_a_branch_that_was_never_pushed_is_refused(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path, push_failures=2)
        with pytest.raises(SETicketFixupNotFinished):
            asyncio.run(self._checkout(root, host).verify(root))

    def test_a_branch_merged_into_the_development_branch_is_refused(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        git(root, "push", "-q", "origin", f"{BRANCH}:develop")
        with pytest.raises(SETicketFixupNotFinished):
            asyncio.run(self._checkout(root, host).verify(root))

    @pytest.mark.parametrize("state", [PullRequestState.CLOSED, PullRequestState.MERGED])
    def test_a_pull_request_that_is_not_open_is_refused(self, tmp_path: Path, state: PullRequestState) -> None:
        root, host = self._finished(tmp_path)
        host.requests[BRANCH] = host.requests[BRANCH].model_copy(update={"state": state})
        with pytest.raises(SETicketFixupNotFinished):
            asyncio.run(self._checkout(root, host).verify(root))

    def test_a_branch_without_a_pull_request_is_refused(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        del host.requests[BRANCH]
        with pytest.raises(SETicketFixupNotFinished):
            asyncio.run(self._checkout(root, host).verify(root))

    def test_a_host_without_pull_requests_gives_no_pull_request(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        host.find_answer = Degradation(
            operation="find_pull_request", reason="The host has none.", instead="Look by hand."
        )
        checkout = self._checkout(root, host)
        assert asyncio.run(checkout.verify(root)) is None
        assert checkout.fetched == git(origin_of(root), "rev-parse", BRANCH)

    def test_an_error_of_the_host_is_not_hidden(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        host.find_answer = SEGitHostRefusedError(host.ID, "find_pull_request", "Refused.", "Try again.")
        with pytest.raises(SEGitHostRefusedError):
            asyncio.run(self._checkout(root, host).verify(root))

    def test_a_remote_branch_that_holds_another_commit_is_refused(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        self._push_from_another_clone(root, tmp_path)
        with pytest.raises(SETicketFixupRemoteMoved):
            asyncio.run(self._checkout(root, host).verify(root))

    def test_a_remote_branch_that_did_not_move_passes_the_last_look(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        checkout = self._checkout(root, host)
        asyncio.run(checkout.verify(root))
        asyncio.run(checkout.unmoved(root))
        assert checkout.fetched == git(origin_of(root), "rev-parse", BRANCH)

    def test_a_remote_branch_that_moves_after_the_verification_is_refused(self, tmp_path: Path) -> None:
        root, host = self._finished(tmp_path)
        checkout = self._checkout(root, host)
        asyncio.run(checkout.verify(root))
        moved = self._push_from_another_clone(root, tmp_path)
        with pytest.raises(SETicketFixupRemoteMoved):
            asyncio.run(checkout.unmoved(root))
        assert git(origin_of(root), "rev-parse", BRANCH) == moved
