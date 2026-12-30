from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest


class PullRequestCounter:
    """Count the checks of a ticket's pull request and write its line of the report.

    Attributes:
        CONFLICT_TEXT (ClassVar[str]): The line of a pull request that conflicts with its base.
        CHECKS_TEXT (ClassVar[str]): The line of any other pull request.
        logger (Logger): The logger of the counter.
    """

    CONFLICT_TEXT: ClassVar[str] = "PR #{number} of {ticket}: conflicts with {base}"
    CHECKS_TEXT: ClassVar[str] = "PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the counter.

        Args:
            logger (Optional[Logger]): The logger of the counter.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine:
        """Count the checks of a pull request by their outcome.

        Args:
            ticket_id (str): The ticket of the pull request.
            request (PullRequest): The pull request, as the Git host reports it.
            conflicts (bool): Whether the pull request conflicts with its base.

        Returns:
            PullRequestLine: The counted line of the pull request.

        Notes:
            - **A check that neither passed nor is pending counts as failed**, so that a cancelled or timed out check,
              or a state a host adds later, is never counted as passed.
        """
        passed = failed = pending = 0
        for check in request.checks:
            match check.state:
                case CheckState.SUCCESS:
                    passed += 1
                case CheckState.PENDING:
                    pending += 1
                case _:
                    failed += 1
        self.logger.debug(
            "Pull request %d of %s: %d passed, %d failed, %d pending.",
            request.number,
            ticket_id,
            passed,
            failed,
            pending,
        )
        return PullRequestLine(
            ticket_id=ticket_id,
            number=request.number,
            base=request.base,
            passed=passed,
            failed=failed,
            pending=pending,
            conflicts=conflicts,
        )

    def text(self, line: PullRequestLine) -> str:
        """Write the report's line of a pull request.

        Args:
            line (PullRequestLine): The counted line of the pull request.

        Returns:
            str: The conflict when the pull request has one, whatever its checks, else the three counts.
        """
        return (self.CONFLICT_TEXT if line.conflicts else self.CHECKS_TEXT).format(
            number=line.number,
            ticket=line.ticket_id,
            base=line.base,
            passed=line.passed,
            failed=line.failed,
            pending=line.pending,
        )
