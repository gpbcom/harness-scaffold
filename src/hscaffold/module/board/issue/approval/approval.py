from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.label.label import ApprovalLabelGuard
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.module.board.issue.label.label import IssueLabels


class IssueApproval:
    """The approval label of the issues an agent files.

    Attributes:
        host (GitHostAdapter): The Git host adapter, whose caller the guard checks.
        tool (ProjectToolAdapter): The project-management tool that removes the label.
        labels (IssueLabels): The labels of the customer issues.
        logger (Logger): Logger instance.

    Notes:
        - **An agent never removes the approval label**: the guard refuses it before the tool is called.
        - A maintainer may also remove the label on the host itself.
    """

    def __init__(
        self,
        host: GitHostAdapter,
        tool: ProjectToolAdapter,
        labels: Optional[IssueLabels] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the approval.

        Args:
            host (GitHostAdapter): The Git host adapter.
            tool (ProjectToolAdapter): The project-management tool.
            labels (Optional[IssueLabels]): The labels, those of the catalogue when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.host = host
        self.tool = tool
        self.labels = labels if labels else IssueLabels.model_validate(AppConfigFile().section("board-issue"))
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def plannable(self, item: BoardItem) -> bool:
        """Tell whether an item may be planned.

        Args:
            item (BoardItem): The board item.

        Returns:
            bool: ``True`` when the item does not carry the approval label.
        """
        return self.labels.approval_label not in item.labels

    async def remove(self, tool_id: str) -> Optional[Degradation]:
        """Remove the approval label of an item, for a person only.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Optional[Degradation]: What the tool could not do, ``None`` when the label is removed.

        Raises:
            SEGitHostReservedError: When the caller is an agent.
        """
        ApprovalLabelGuard(self.host, self.labels.approval_label).check_removal(self.labels.approval_label)
        result = await self.tool.remove_label(tool_id, self.labels.approval_label)
        self.logger.info("Removed the label %s of the item %s.", self.labels.approval_label, tool_id)
        return result
