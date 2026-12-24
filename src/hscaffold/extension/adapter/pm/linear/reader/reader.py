from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import match
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.linear.account.account import LinearAccount
from hscaffold.model.extension.adapter.pm.linear.issue.inverse.inverse import LinearInverseRelation
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class LinearIssueReader:
    """Reads one Linear issue as the ``BoardItem`` of E-F6-01.

    Attributes:
        ROADMAP_ID_PATTERN (ClassVar[str]): The pattern of the roadmap ID that opens a title.
        CLOSED_STATE_TYPES (ClassVar[Tuple[str, ...]]): The Linear state types of a closed issue.
        BLOCKS (ClassVar[str]): The relation type of a blocking issue.
        mapping (Optional[ColumnMapping]): The columns of the ticket states, if known.
        logger (Logger): Logger of the reader.

    Notes:
        - The column comes only from the mapping (BR-F6-06).
    """

    ROADMAP_ID_PATTERN: ClassVar[str] = r"^([PET]\d+(?:\.\d+)?)(?=[\s:]|$)"
    CLOSED_STATE_TYPES: ClassVar[Tuple[str, ...]] = ("completed", "canceled")
    BLOCKS: ClassVar[str] = "blocks"

    def __init__(self, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.mapping = mapping
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _account(self, assignee: Optional[LinearAccount]) -> Optional[ToolAccount]:
        """Read the assignee of an issue.

        Args:
            assignee (Optional[LinearAccount]): The assignee, if any.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when unassigned.
        """
        if assignee is None:
            self.logger.debug("The issue has no assignee.")
            return None
        return ToolAccount(id=assignee.id, display_name=assignee.name)

    def _blockers(self, relations: List[LinearInverseRelation]) -> List[str]:
        """Read the roadmap IDs that block an issue.

        Args:
            relations (List[LinearInverseRelation]): The inverse relations of the issue.

        Returns:
            List[str]: The roadmap IDs of the blocking issues, in order.
        """
        blockers: List[str] = []
        for relation in relations:
            if relation.type != self.BLOCKS:
                continue
            blocker = self.roadmap_id(relation.issue.title)
            if blocker:
                blockers.append(blocker)
        self.logger.debug("Found %d blocking issues.", len(blockers))
        return blockers

    def _column(self, name: str) -> Optional[TicketState]:
        """Read the column of an issue from the mapping.

        Args:
            name (str): The name of the state.

        Returns:
            Optional[TicketState]: The state, ``None`` without a mapping.
        """
        if self.mapping is None:
            self.logger.debug("No column mapping is set.")
            return None
        return self.mapping.state_of(name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def roadmap_id(self, title: str) -> Optional[str]:
        """Return the roadmap ID that opens a title.

        Args:
            title (str): The title of an issue.

        Returns:
            Optional[str]: The roadmap ID, ``None`` when the title has none.
        """
        found = match(self.ROADMAP_ID_PATTERN, title)
        if found is None:
            self.logger.debug("Title %r opens with no roadmap ID.", title)
            return None
        return found.group(1)

    def kind_of(self, roadmap_id: str) -> BoardItemKind:
        """Return the kind of item a roadmap ID names.

        Args:
            roadmap_id (str): The roadmap ID.

        Returns:
            BoardItemKind: The kind, ``TICKET`` for an unknown letter.
        """
        match roadmap_id[:1]:
            case "P":
                return BoardItemKind.PHASE
            case "E":
                return BoardItemKind.EPIC
            case "T":
                return BoardItemKind.TICKET
            case _:
                self.logger.warning("Roadmap ID %r has no known kind, read as a ticket.", roadmap_id)
                return BoardItemKind.TICKET

    def read(self, issue: LinearIssue) -> Optional[BoardItem]:
        """Read one Linear issue as a board item.

        Args:
            issue (LinearIssue): The issue.

        Returns:
            Optional[BoardItem]: The item, ``None`` when the title opens with no roadmap ID.
        """
        roadmap_id = self.roadmap_id(issue.title)
        if roadmap_id is None:
            self.logger.debug("Skipped issue %r: its title has no roadmap ID.", issue.title)
            return None
        return BoardItem(
            roadmap_id=roadmap_id,
            kind=self.kind_of(roadmap_id),
            title=issue.title,
            tool_id=issue.id,
            url=issue.url,
            parent=self.roadmap_id(issue.parent.title) if issue.parent else None,
            blocked_by=self._blockers(issue.inverse_relations.nodes),
            column=self._column(issue.state.name),
            closed=issue.state.type in self.CLOSED_STATE_TYPES,
            assignee=self._account(issue.assignee),
            milestone=issue.project.name if issue.project else None,
            labels=[label.name for label in issue.labels.nodes],
        )
