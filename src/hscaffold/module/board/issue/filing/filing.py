from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.filed.filed import FiledCustomerIssue
from hscaffold.model.module.board.issue.label.label import IssueLabels
from hscaffold.module.board.issue.exception import SEIssueFilingFailed, SEIssueFilingUnavailable


class CustomerIssueFiling:
    """File a customer issue on the Git host and put it in the first column of the board (UC-F6-07).

    Attributes:
        host (GitHostAdapter): The Git host that makes the issue.
        tool (Optional[ProjectToolAdapter]): The project tool of the board, or ``None``.
        labels (IssueLabels): The labels and colours of the customer issues.
        logger (Logger): Logger instance.

    Notes:
        - The issue is made on the host first, and only then put on the board.
        - **A board failure is reported in ``board_problem`` and never raised**: the issue exists on the host.
        - **The body of the issue is never logged**, only its number, address and labels.
        - The board call changes no tracked file (BR-F6-02).
    """

    def __init__(
        self,
        host: GitHostAdapter,
        tool: Optional[ProjectToolAdapter] = None,
        labels: Optional[IssueLabels] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the filing.

        Args:
            host (GitHostAdapter): The Git host.
            tool (Optional[ProjectToolAdapter]): The project tool, no board when ``None``.
            labels (Optional[IssueLabels]): The labels, those of the catalogue when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.host = host
        self.tool = tool
        self.labels = labels if labels else IssueLabels.model_validate(AppConfigFile().section("board-issue"))
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _board(self, address: str) -> Optional[str]:
        """Put the issue in the first column, giving the problem when it cannot.

        Args:
            address (str): The address of the issue.

        Returns:
            Optional[str]: ``None`` when the issue is on the board, else why it is not.
        """
        if self.tool is None:
            self.logger.debug("No project tool, the issue is not put on the board.")
            return None
        try:
            moved = await self.tool.move_item(address, TicketState.BACKLOG)
        except SEProjectToolError as error:
            self.logger.warning("Issue %s is not on the board: %s", address, error.cause)
            return error.cause or type(error).__name__
        if isinstance(moved, BoardItem):
            self.logger.debug("Issue %s is on the board.", address)
            return None
        self.logger.warning("Issue %s is not on the board: %s", address, moved.reason)
        return moved.reason

    async def _ensure_labels(self, names: List[str], colours: List[str]) -> None:
        """Make each label on the host, warning when the host cannot.

        Args:
            names (List[str]): The label names.
            colours (List[str]): The colour of each label, in the same order.
        """
        for name, colour in zip(names, colours, strict=True):
            degradation = await self.host.ensure_label(name, colour)
            if isinstance(degradation, Degradation):
                self.logger.warning("Label %s was not ensured: %s", name, degradation.reason)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue:
        """File one customer issue.

        Args:
            title (str): The title of the issue.
            body (str): The body of the issue.
            kind (CustomerIssueKind): The kind of the issue.

        Returns:
            FiledCustomerIssue: The issue and where it stands on the board.

        Raises:
            SEIssueFilingUnavailable: If the host cannot create issues.
            SEIssueFilingFailed: If the host refuses or does not answer.
        """
        names = [self.labels.label_of(kind)]
        colours = [self.labels.colour_of(kind)]
        if self.host.caller == GitCaller.AGENT:
            names.append(self.labels.approval_label)
            colours.append(self.labels.approval_colour)
        await self._ensure_labels(names, colours)
        try:
            created = await self.host.create_issue(title, body, names)
        except SEGitHostError as error:
            self.logger.error("The host failed to create the issue: %s", type(error).__name__)
            raise SEIssueFilingFailed(
                "The Git host could not create the issue.",
                "Check the host and the token, then file it again.",
            ) from error
        if isinstance(created, Degradation):
            self.logger.error("The host cannot create issues: %s", created.reason)
            raise SEIssueFilingUnavailable(
                f"The Git host cannot create issues: {created.reason}",
                created.instead,
            )
        problem = await self._board(created.address)
        self.logger.info("Filed issue %d at %s with labels %s.", created.number, created.address, names)
        return FiledCustomerIssue(
            issue=created,
            kind=kind,
            labels=names,
            awaiting_approval=self.labels.approval_label in names,
            on_board=self.tool is not None and problem is None,
            board_problem=problem,
        )
