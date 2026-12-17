from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class GitLabIssueReader:
    """Read a GitLab issue and its links as a ``BoardItem``.

    Attributes:
        ROADMAP_ID_PATTERN (ClassVar[str]): The pattern of the roadmap ID that opens an issue title.
        OPEN_COLUMN (ClassVar[str]): GitLab's built-in first list.
        CLOSED_COLUMN (ClassVar[str]): GitLab's built-in last list.
        SCOPE_SEPARATOR (ClassVar[str]): The separator of a scoped label.
        FINGERPRINT_PATTERN (ClassVar[str]): The pattern of the fingerprint line of a description.
        mapping (Optional[ColumnMapping]): The columns of the ticket states.
        logger (Logger): Logger of the reader.

    Notes:
        - It is pure: it makes no call, reads no file and raises nothing of its own.
        - A closed issue sits in GitLab's built-in Closed list whatever its labels, so it reads as ``DONE``.
        - **The ``relates_to`` rule of the parent is what lets the closest link of an instance without epics be read
          back**: a ticket takes the first related epic or phase, an epic the first related phase.
        - The JSON is not trusted: a missing or wrong field gives an empty value or ``None``, never a crash.
    """

    ROADMAP_ID_PATTERN: ClassVar[str] = r"^(P\d+|E\d+\.\d+|T\d+\.\d+)(?=[\s:]|$)"
    OPEN_COLUMN: ClassVar[str] = "Open"
    CLOSED_COLUMN: ClassVar[str] = "Closed"
    SCOPE_SEPARATOR: ClassVar[str] = "::"
    FINGERPRINT_PATTERN: ClassVar[str] = r"^<!-- hscaffold-fingerprint: (.+) -->$"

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

    def _is_int(self, value: JsonValue) -> bool:
        """Tell whether a value is an integer other than a boolean.

        Args:
            value (JsonValue): The raw value.

        Returns:
            bool: ``True`` for an ``int`` that is no ``bool``.
        """
        return isinstance(value, int) and not isinstance(value, bool)

    def _labels(self, issue: Dict[str, JsonValue]) -> List[str]:
        """Return the labels of an issue, in order.

        Args:
            issue (Dict[str, JsonValue]): The issue.

        Returns:
            List[str]: The labels that are non-empty strings.
        """
        raw = issue.get("labels")
        labels = [label for label in raw if isinstance(label, str) and label] if isinstance(raw, list) else []
        self.logger.debug("Found %d labels.", len(labels))
        return labels

    def _milestone(self, issue: Dict[str, JsonValue]) -> Optional[str]:
        """Return the milestone title of an issue.

        Args:
            issue (Dict[str, JsonValue]): The issue.

        Returns:
            Optional[str]: The title, or ``None``.
        """
        milestone = issue.get("milestone")
        title = milestone.get("title") if isinstance(milestone, dict) else None
        self.logger.debug("Read the milestone of a GitLab issue: %s.", bool(title))
        return title if isinstance(title, str) and title.strip() else None

    def _assignee(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]:
        """Return the first assignee of an issue as an account.

        Args:
            issue (Dict[str, JsonValue]): The issue.

        Returns:
            Optional[ToolAccount]: The account, or ``None`` without a usable assignee.
        """
        assignees = issue.get("assignees")
        if isinstance(assignees, list):
            for user in assignees:
                account = self.account_of(user)
                if account is not None:
                    return account
        self.logger.debug("A GitLab issue has no usable assignee.")
        return None

    def _linked(self, issue: Dict[str, JsonValue], links: List[Dict[str, JsonValue]], link_type: str) -> List[str]:
        """Return the titles of the links of one type that are in the project of the issue.

        Args:
            issue (Dict[str, JsonValue]): The issue.
            links (List[Dict[str, JsonValue]]): The links of the issue.
            link_type (str): The link type to keep.

        Returns:
            List[str]: The titles, in link order.
        """
        titles: List[str] = []
        for link in links:
            if not isinstance(link, dict) or link.get("link_type") != link_type:
                continue
            if link.get("project_id") != issue.get("project_id"):
                self.logger.debug("Ignored a link of another project.")
                continue
            title = link.get("title")
            if isinstance(title, str):
                titles.append(title)
        return titles

    def _parent(
        self, issue: Dict[str, JsonValue], links: List[Dict[str, JsonValue]], kind: BoardItemKind
    ) -> Optional[str]:
        """Return the roadmap ID of the parent of an issue.

        Args:
            issue (Dict[str, JsonValue]): The issue.
            links (List[Dict[str, JsonValue]]): The links of the issue.
            kind (BoardItemKind): The kind of the issue.

        Returns:
            Optional[str]: The roadmap ID of its epic, else of the first related issue of a higher kind, else ``None``.
        """
        epic = issue.get("epic")
        epic_title = epic.get("title") if isinstance(epic, dict) else None
        if isinstance(epic_title, str):
            from_epic = self.roadmap_id(epic_title)
            if from_epic is not None:
                return from_epic
        for title in self._linked(issue, links, "relates_to"):
            related = self.roadmap_id(title)
            if related is None:
                continue
            match kind:
                case BoardItemKind.TICKET if self.kind_of(related) in (BoardItemKind.EPIC, BoardItemKind.PHASE):
                    return related
                case BoardItemKind.EPIC if self.kind_of(related) == BoardItemKind.PHASE:
                    return related
                case _:
                    continue
        self.logger.debug("A GitLab issue has no parent.")
        return None

    def _blocked_by(self, issue: Dict[str, JsonValue], links: List[Dict[str, JsonValue]]) -> List[str]:
        """Return the roadmap IDs of the issues that block an issue.

        Args:
            issue (Dict[str, JsonValue]): The issue.
            links (List[Dict[str, JsonValue]]): The links of the issue.

        Returns:
            List[str]: The roadmap IDs, in link order.
        """
        blocked_by: List[str] = []
        for title in self._linked(issue, links, "is_blocked_by"):
            roadmap_id = self.roadmap_id(title)
            if roadmap_id is not None:
                blocked_by.append(roadmap_id)
        self.logger.debug("Found %d blocking issues.", len(blocked_by))
        return blocked_by

    ############################
    # Publicly Exposed Methods #
    ############################

    def roadmap_id(self, title: str) -> Optional[str]:
        """Return the roadmap ID that opens a title.

        Args:
            title (str): The title.

        Returns:
            Optional[str]: The roadmap ID, or ``None``.
        """
        found = compile_pattern(self.ROADMAP_ID_PATTERN).match(title.strip())
        self.logger.debug("Matched the roadmap ID of %r: %s.", title, bool(found))
        return found.group(1) if found else None

    def kind_of(self, roadmap_id: str) -> BoardItemKind:
        """Return the kind of item a roadmap ID names.

        Args:
            roadmap_id (str): The roadmap ID.

        Returns:
            BoardItemKind: ``PHASE`` for ``P``, ``EPIC`` for ``E``, else ``TICKET``.
        """
        match roadmap_id[:1]:
            case "P":
                return BoardItemKind.PHASE
            case "E":
                return BoardItemKind.EPIC
            case _:
                return BoardItemKind.TICKET

    def fingerprint_of(self, issue: Dict[str, JsonValue]) -> Optional[str]:
        """Return the fingerprint written on a line of the description of an issue.

        Args:
            issue (Dict[str, JsonValue]): The issue.

        Returns:
            Optional[str]: The fingerprint, or ``None``.
        """
        description = issue.get("description")
        if not isinstance(description, str):
            return None
        pattern = compile_pattern(self.FINGERPRINT_PATTERN)
        for line in description.splitlines():
            found = pattern.match(line.rstrip())
            if found:
                self.logger.debug("Found a fingerprint in a description.")
                return found.group(1)
        return None

    def account_of(self, user: JsonValue) -> Optional[ToolAccount]:
        """Return a GitLab user as an account.

        Args:
            user (JsonValue): The raw user.

        Returns:
            Optional[ToolAccount]: The account, or ``None`` without a username.
        """
        if not isinstance(user, dict):
            return None
        username = user.get("username")
        if not isinstance(username, str) or not username.strip():
            self.logger.debug("A GitLab user has no username.")
            return None
        name = user.get("name")
        display_name = name if isinstance(name, str) and name.strip() else username
        return ToolAccount(id=username, display_name=display_name)

    def column_of(self, issue: Dict[str, JsonValue]) -> Optional[TicketState]:
        """Return the state of the column that holds an issue.

        Args:
            issue (Dict[str, JsonValue]): The issue.

        Returns:
            Optional[TicketState]: ``None`` without a mapping, ``DONE`` for a closed issue, else the first state whose
                column is one of its labels, else the state of the open list.
        """
        if self.mapping is None:
            self.logger.debug("No column mapping: a GitLab issue has no column.")
            return None
        if issue.get("state") == "closed":
            self.logger.debug("A closed GitLab issue is done.")
            return TicketState.DONE
        labels = self._labels(issue)
        for state in ColumnMapping.STATES:
            if self.mapping.column_for(state) in labels:
                return state
        self.logger.debug("A GitLab issue has no column label: it is in the open list.")
        return self.mapping.state_of(self.OPEN_COLUMN)

    def stale_columns(self, issue: Dict[str, JsonValue], column: str) -> List[str]:
        """Return the labels to remove when an issue enters a column.

        Args:
            issue (Dict[str, JsonValue]): The issue.
            column (str): The column it enters.

        Returns:
            List[str]: The labels, in order, that are another mapped column or share the scope of the column.
        """
        mapped = (
            {self.mapping.column_for(state) for state in ColumnMapping.STATES} if self.mapping is not None else set()
        )
        scope = column.rpartition(self.SCOPE_SEPARATOR)[0] if self.SCOPE_SEPARATOR in column else None
        stale: List[str] = []
        for label in self._labels(issue):
            if label == column:
                continue
            same_scope = scope is not None and label.rpartition(self.SCOPE_SEPARATOR)[0] == scope
            if label in mapped or same_scope:
                stale.append(label)
        self.logger.debug("Found %d stale columns.", len(stale))
        return stale

    def read(self, issue: Dict[str, JsonValue], links: List[Dict[str, JsonValue]]) -> Optional[BoardItem]:
        """Read one issue as a board item.

        Args:
            issue (Dict[str, JsonValue]): The issue.
            links (List[Dict[str, JsonValue]]): The answer of the links endpoint of the issue.

        Returns:
            Optional[BoardItem]: The item, or ``None`` for an issue with no int iid, no title, no roadmap ID, or with
                a fingerprint.
        """
        iid = issue.get("iid")
        title = issue.get("title")
        if not self._is_int(iid) or not isinstance(title, str):
            self.logger.warning("Skipped a GitLab issue without an int iid or a str title.")
            return None
        roadmap_id = self.roadmap_id(title)
        if roadmap_id is None:
            self.logger.debug("Skipped GitLab issue %s: its title opens with no roadmap ID.", iid)
            return None
        if self.fingerprint_of(issue) is not None:
            self.logger.debug("Skipped GitLab issue %s: it carries a fingerprint.", iid)
            return None
        kind = self.kind_of(roadmap_id)
        url = issue.get("web_url")
        item = BoardItem(
            roadmap_id=roadmap_id,
            kind=kind,
            title=title,
            tool_id=str(iid),
            url=url if isinstance(url, str) and url.strip() else None,
            parent=self._parent(issue, links, kind),
            blocked_by=self._blocked_by(issue, links),
            column=self.column_of(issue),
            closed=issue.get("state") == "closed",
            assignee=self._assignee(issue),
            milestone=self._milestone(issue),
            pull_request=None,
            labels=self._labels(issue),
        )
        self.logger.debug("Read GitLab issue %s as %s.", iid, roadmap_id)
        return item
