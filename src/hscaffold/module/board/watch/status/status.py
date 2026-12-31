from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.module.board.watch.enums import MergeStatus
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class WatchStatus:
    """Turn a pull request of the host into the CI, review and merge status of its watch (E-F6-04).

    Attributes:
        DEFAULT_AUTOMERGE_LABEL (ClassVar[str]): The label that sets a pull request to merge by itself.
        automerge_label (str): The label looked for.
        logger (Logger): The logger of the status.

    Notes:
        - ``MergeStatus.BEHIND`` is never derived, since the host gives no such state.
    """

    DEFAULT_AUTOMERGE_LABEL: ClassVar[str] = "automerge"

    def __init__(self, automerge_label: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the status.

        Args:
            automerge_label (Optional[str]): The automerge label, the default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.automerge_label = automerge_label if automerge_label else self.DEFAULT_AUTOMERGE_LABEL
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def checks(self, runs: Sequence[CheckRun]) -> CheckState:
        """Give the worst state of the checks.

        Args:
            runs (Sequence[CheckRun]): The checks of a pull request.

        Returns:
            CheckState: ``FAILURE`` when one failed, else ``PENDING`` when one is pending, else ``SUCCESS``.
        """
        states = {run.state for run in runs}
        worst = CheckState.SUCCESS
        if CheckState.FAILURE in states:
            worst = CheckState.FAILURE
        elif CheckState.PENDING in states:
            worst = CheckState.PENDING
        self.logger.debug("The %d checks give %s.", len(runs), worst.value)
        return worst

    def failed(self, runs: Sequence[CheckRun]) -> List[str]:
        """Name the failed checks.

        Args:
            runs (Sequence[CheckRun]): The checks of a pull request.

        Returns:
            List[str]: The names, sorted.
        """
        names = sorted(run.name for run in runs if run.state is CheckState.FAILURE)
        self.logger.debug("Found %d failed checks.", len(names))
        return names

    def review(self, pull: PullRequest) -> ReviewState:
        """Give the review decision of a pull request.

        Args:
            pull (PullRequest): The pull request.

        Returns:
            ReviewState: The decision of the host, or ``APPROVED`` when there is none and there is an approval.
        """
        state = pull.review_state
        if state is ReviewState.NONE and pull.approvals:
            state = ReviewState.APPROVED
        self.logger.debug("The review of the pull request %d is %s.", pull.number, state.value)
        return state

    def merge(self, pull: PullRequest, checks: CheckState, review: ReviewState) -> MergeStatus:
        """Say whether a pull request will merge, or the first thing that holds it.

        Args:
            pull (PullRequest): The pull request.
            checks (CheckState): The state of its checks.
            review (ReviewState): Its review decision.

        Returns:
            MergeStatus: The status.
        """
        if self.automerge_label not in pull.labels:
            status = MergeStatus.NO_AUTOMERGE
        elif pull.mergeable is False:
            status = MergeStatus.CONFLICTS
        elif checks is not CheckState.SUCCESS:
            status = MergeStatus.WAITS_FOR_CHECKS
        elif review is not ReviewState.APPROVED:
            status = MergeStatus.WAITS_FOR_APPROVAL
        else:
            status = MergeStatus.WILL_MERGE
        self.logger.debug("The merge of the pull request %d is %s.", pull.number, status.value)
        return status

    def watch(
        self,
        pull: PullRequest,
        ticket: Optional[str],
        previous: Optional[PullRequestWatch],
        read_at: datetime,
    ) -> PullRequestWatch:
        """Build the watch of a pull request.

        Args:
            pull (PullRequest): The pull request as the host gives it.
            ticket (Optional[str]): The ticket it delivers, if any.
            previous (Optional[PullRequestWatch]): The watch of the last round, if any.
            read_at (datetime): When the pull request was read, in UTC.

        Returns:
            PullRequestWatch: The watch, with the comments and the round of ``previous`` and no title.
        """
        checks = self.checks(pull.checks)
        review = self.review(pull)
        watch = PullRequestWatch.model_validate(
            {
                "number": pull.number,
                "url": pull.address,
                "title": None,
                "ticket": ticket,
                "head": pull.head,
                "base": pull.base,
                "head-sha": pull.head_commit,
                "draft": pull.draft,
                "automerge": self.automerge_label in pull.labels,
                "checks": checks,
                "failed-checks": self.failed(pull.checks),
                "review": review,
                "merge": self.merge(pull, checks, review),
                "comments": previous.comments if previous else [],
                "round": previous.round if previous else None,
                "read-at": read_at,
            }
        )
        self.logger.info("Read the status of the pull request %d.", pull.number)
        return watch
