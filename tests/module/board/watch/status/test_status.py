from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, MergeStatus, RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.status.status import WatchStatus


class TestWatchStatus:
    READ_AT = datetime(2026, 12, 29, 9, 0, 12, tzinfo=UTC)

    def _runs(self, *states: CheckState) -> List[CheckRun]:
        return [CheckRun(name=f"check-{index}", state=state) for index, state in enumerate(states)]

    def _approval(self) -> Approval:
        return Approval(account=GitAccount(login="ana-martin"), approved_at=self.READ_AT)

    def _pull(
        self,
        labels: Optional[List[str]] = None,
        checks: Optional[List[CheckRun]] = None,
        approvals: Optional[List[Approval]] = None,
        review_state: ReviewState = ReviewState.NONE,
        mergeable: Optional[bool] = None,
        draft: bool = False,
    ) -> PullRequest:
        return PullRequest(
            number=42,
            address="https://github.com/acme/shop/pull/42",
            head="feature/tickets",
            base="develop",
            head_commit="9f2c41a",
            draft=draft,
            labels=labels or [],
            checks=checks or [],
            approvals=approvals or [],
            review_state=review_state,
            mergeable=mergeable,
        )

    def test_the_default_automerge_label_is_automerge(self) -> None:
        assert WatchStatus.DEFAULT_AUTOMERGE_LABEL == "automerge"

    @pytest.mark.parametrize(
        ("states", "worst"),
        [
            ((), CheckState.SUCCESS),
            ((CheckState.SUCCESS, CheckState.SUCCESS), CheckState.SUCCESS),
            ((CheckState.SUCCESS, CheckState.PENDING), CheckState.PENDING),
            ((CheckState.PENDING, CheckState.FAILURE, CheckState.SUCCESS), CheckState.FAILURE),
            ((CheckState.FAILURE, CheckState.PENDING), CheckState.FAILURE),
        ],
    )
    def test_the_worst_check_gives_the_state(self, states: Tuple[CheckState, ...], worst: CheckState) -> None:
        assert WatchStatus().checks(self._runs(*states)) == worst

    def test_the_failed_checks_are_named_in_order(self) -> None:
        runs = [
            CheckRun(name="python / pytest", state=CheckState.FAILURE),
            CheckRun(name="lint", state=CheckState.SUCCESS),
            CheckRun(name="build", state=CheckState.FAILURE),
            CheckRun(name="e2e", state=CheckState.PENDING),
        ]

        assert WatchStatus().failed(runs) == ["build", "python / pytest"]

    def test_no_failed_check_gives_an_empty_list(self) -> None:
        assert WatchStatus().failed(self._runs(CheckState.SUCCESS, CheckState.PENDING)) == []

    @pytest.mark.parametrize(
        ("review_state", "approved", "expected"),
        [
            (ReviewState.NONE, False, ReviewState.NONE),
            (ReviewState.NONE, True, ReviewState.APPROVED),
            (ReviewState.APPROVED, False, ReviewState.APPROVED),
            (ReviewState.CHANGES_REQUESTED, False, ReviewState.CHANGES_REQUESTED),
            (ReviewState.CHANGES_REQUESTED, True, ReviewState.CHANGES_REQUESTED),
        ],
    )
    def test_an_approval_counts_only_when_there_is_no_review_decision(
        self, review_state: ReviewState, approved: bool, expected: ReviewState
    ) -> None:
        approvals = [self._approval()] if approved else []

        assert WatchStatus().review(self._pull(review_state=review_state, approvals=approvals)) == expected

    @pytest.mark.parametrize(
        ("labelled", "mergeable", "checks", "review", "expected"),
        [
            (False, False, CheckState.FAILURE, ReviewState.NONE, MergeStatus.NO_AUTOMERGE),
            (False, True, CheckState.SUCCESS, ReviewState.APPROVED, MergeStatus.NO_AUTOMERGE),
            (True, False, CheckState.FAILURE, ReviewState.NONE, MergeStatus.CONFLICTS),
            (True, False, CheckState.SUCCESS, ReviewState.APPROVED, MergeStatus.CONFLICTS),
            (True, True, CheckState.FAILURE, ReviewState.NONE, MergeStatus.WAITS_FOR_CHECKS),
            (True, None, CheckState.PENDING, ReviewState.APPROVED, MergeStatus.WAITS_FOR_CHECKS),
            (True, True, CheckState.SUCCESS, ReviewState.NONE, MergeStatus.WAITS_FOR_APPROVAL),
            (True, None, CheckState.SUCCESS, ReviewState.CHANGES_REQUESTED, MergeStatus.WAITS_FOR_APPROVAL),
            (True, True, CheckState.SUCCESS, ReviewState.APPROVED, MergeStatus.WILL_MERGE),
            (True, None, CheckState.SUCCESS, ReviewState.APPROVED, MergeStatus.WILL_MERGE),
        ],
    )
    def test_the_first_thing_in_the_way_of_the_merge_is_reported(
        self,
        labelled: bool,
        mergeable: Optional[bool],
        checks: CheckState,
        review: ReviewState,
        expected: MergeStatus,
    ) -> None:
        pull = self._pull(labels=["automerge"] if labelled else ["docs"], mergeable=mergeable)

        assert WatchStatus().merge(pull, checks, review) == expected

    def test_a_configured_label_replaces_the_default_one(self) -> None:
        status = WatchStatus("ship-it")

        configured = status.merge(self._pull(labels=["ship-it"]), CheckState.SUCCESS, ReviewState.APPROVED)
        default = status.merge(self._pull(labels=["automerge"]), CheckState.SUCCESS, ReviewState.APPROVED)

        assert configured == MergeStatus.WILL_MERGE
        assert default == MergeStatus.NO_AUTOMERGE

    def test_a_first_watch_is_taken_from_the_pull_request(self) -> None:
        pull = self._pull(
            labels=["automerge"],
            checks=[CheckRun(name="python / pytest", state=CheckState.FAILURE)],
            approvals=[self._approval()],
            draft=True,
        )

        watch = WatchStatus().watch(pull, "T6.03", None, self.READ_AT)

        assert watch == PullRequestWatch.model_validate(
            {
                "number": 42,
                "url": "https://github.com/acme/shop/pull/42",
                "title": None,
                "ticket": "T6.03",
                "head": "feature/tickets",
                "base": "develop",
                "head-sha": "9f2c41a",
                "draft": True,
                "automerge": True,
                "checks": CheckState.FAILURE,
                "failed-checks": ["python / pytest"],
                "review": ReviewState.APPROVED,
                "merge": MergeStatus.WAITS_FOR_CHECKS,
                "comments": [],
                "round": None,
                "read-at": self.READ_AT,
            }
        )

    def test_a_pull_request_without_the_label_or_a_ticket_is_watched_as_such(self) -> None:
        watch = WatchStatus().watch(self._pull(), None, None, self.READ_AT)

        assert watch.ticket is None
        assert watch.automerge is False
        assert watch.merge == MergeStatus.NO_AUTOMERGE

    def test_a_later_watch_keeps_the_comments_and_the_round_of_the_previous_one(self) -> None:
        comment = WatchedComment.model_validate(
            {
                "id": "1744120",
                "author": "ana-martin",
                "allowed": True,
                "body-sha": "a" * 64,
                "verdict": CommentVerdict.SIMPLE,
                "reason": "one change",
                "outcome": CommentOutcome.PLANNED,
            }
        )
        fix_round = FixRound(id="T6.03-r1", comments=["1744120"], gate=RoundGate.PLAN_APPROVAL)
        status = WatchStatus()
        first = status.watch(self._pull(), "T6.03", None, self.READ_AT)
        previous = first.model_copy(update={"comments": [comment], "round": fix_round})
        later = datetime(2026, 12, 29, 10, 0, 0, tzinfo=UTC)
        pull = self._pull(labels=["automerge"], review_state=ReviewState.APPROVED)

        watch = status.watch(pull, "T6.03", previous, later)

        assert watch.comments == [comment]
        assert watch.round == fix_round
        assert watch.merge == MergeStatus.WILL_MERGE
        assert watch.read_at == later
