from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import match
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class LinearIssueReader:
    """Reads one Linear issue node as the ``BoardItem`` of E-F6-01.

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

    def _object(self, value: JsonValue) -> Dict[str, JsonValue]:
        """Return a JSON value as an object, empty when it is not one.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Dict[str, JsonValue]: The object, or an empty one.
        """
        if isinstance(value, dict):
            return value
        self.logger.debug("A JSON value is no object, read as an empty one.")
        return {}

    def _nodes(self, value: JsonValue) -> List[JsonValue]:
        """Return the ``nodes`` of a Linear connection.

        Args:
            value (JsonValue): The raw connection.

        Returns:
            List[JsonValue]: The nodes, empty when there are none.
        """
        nodes = self._object(value).get("nodes")
        if isinstance(nodes, list):
            return nodes
        self.logger.debug("A connection has no nodes.")
        return []

    def _text(self, value: JsonValue) -> Optional[str]:
        """Return a JSON value as a string, ``None`` when it is not one.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[str]: The string, or ``None``.
        """
        if isinstance(value, str):
            return value
        self.logger.debug("A JSON value is no string.")
        return None

    def _account(self, value: JsonValue) -> Optional[ToolAccount]:
        """Read the assignee of an issue.

        Args:
            value (JsonValue): The raw assignee.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when unassigned.
        """
        assignee = self._object(value)
        if not assignee:
            self.logger.debug("The issue has no assignee.")
            return None
        return ToolAccount(id=self._text(assignee.get("id")) or "", display_name=self._text(assignee.get("name")) or "")

    def _blockers(self, value: JsonValue) -> List[str]:
        """Read the roadmap IDs that block an issue.

        Args:
            value (JsonValue): The raw ``inverseRelations`` connection.

        Returns:
            List[str]: The roadmap IDs of the blocking issues, in order.
        """
        blockers: List[str] = []
        for relation in self._nodes(value):
            fields = self._object(relation)
            if fields.get("type") != self.BLOCKS:
                continue
            blocker = self.roadmap_id(self._text(self._object(fields.get("issue")).get("title")) or "")
            if blocker:
                blockers.append(blocker)
        self.logger.debug("Found %d blocking issues.", len(blockers))
        return blockers

    def _column(self, value: JsonValue) -> Optional[TicketState]:
        """Read the column of an issue from the mapping.

        Args:
            value (JsonValue): The raw name of the state.

        Returns:
            Optional[TicketState]: The state, ``None`` without a mapping.
        """
        if self.mapping is None:
            self.logger.debug("No column mapping is set.")
            return None
        return self.mapping.state_of(self._text(value) or "")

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

    def read(self, node: Dict[str, JsonValue]) -> Optional[BoardItem]:
        """Read one Linear issue node as a board item.

        Args:
            node (Dict[str, JsonValue]): The issue node.

        Returns:
            Optional[BoardItem]: The item, ``None`` when the title opens with no roadmap ID.
        """
        title = self._text(node.get("title")) or ""
        roadmap_id = self.roadmap_id(title)
        if roadmap_id is None:
            self.logger.debug("Skipped issue %r: its title has no roadmap ID.", title)
            return None
        state = self._object(node.get("state"))
        project = self._object(node.get("project"))
        parent = self._object(node.get("parent"))
        labels = [self._text(self._object(label).get("name")) for label in self._nodes(node.get("labels"))]
        return BoardItem(
            roadmap_id=roadmap_id,
            kind=self.kind_of(roadmap_id),
            title=title,
            tool_id=self._text(node.get("id")),
            url=self._text(node.get("url")),
            parent=self.roadmap_id(self._text(parent.get("title")) or "") or None,
            blocked_by=self._blockers(node.get("inverseRelations")),
            column=self._column(state.get("name")),
            closed=state.get("type") in self.CLOSED_STATE_TYPES,
            assignee=self._account(node.get("assignee")),
            milestone=self._text(project.get("name")) or None,
            labels=[label for label in labels if label],
        )
