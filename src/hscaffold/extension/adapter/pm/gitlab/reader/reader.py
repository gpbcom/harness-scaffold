from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import compile as compile_pattern
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.link.link import GitLabIssueLink
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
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
        - It reads the models the client validated, so it never checks the shape of GitLab's JSON itself.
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

    def _milestone(self, issue: GitLabIssue) -> Optional[str]:
        """Return the milestone title of an issue.

        Args:
            issue (GitLabIssue): The issue.

        Returns:
            Optional[str]: The title, or ``None``.
        """
        title = issue.milestone.title if issue.milestone is not None else None
        self.logger.debug("Read the milestone of a GitLab issue: %s.", title is not None)
        return title

    def _assignee(self, issue: GitLabIssue) -> Optional[ToolAccount]:
        """Return the first assignee of an issue as an account.

        Args:
            issue (GitLabIssue): The issue.

        Returns:
            Optional[ToolAccount]: The account, or ``None`` without an assignee.
        """
        if issue.assignees:
            return self.account_of(issue.assignees[0])
        self.logger.debug("A GitLab issue has no assignee.")
        return None

    def _linked(self, issue: GitLabIssue, links: List[GitLabIssueLink], link_type: str) -> List[str]:
        """Return the titles of the links of one type that are in the project of the issue.

        Args:
            issue (GitLabIssue): The issue.
            links (List[GitLabIssueLink]): The links of the issue.
            link_type (str): The link type to keep.

        Returns:
            List[str]: The titles, in link order.
        """
        titles: List[str] = []
        for link in links:
            if link.link_type != link_type:
                continue
            if link.project_id != issue.project_id:
                self.logger.debug("Ignored a link of another project.")
                continue
            titles.append(link.title)
        return titles

    def _parent(self, issue: GitLabIssue, links: List[GitLabIssueLink], kind: BoardItemKind) -> Optional[str]:
        """Return the roadmap ID of the parent of an issue.

        Args:
            issue (GitLabIssue): The issue.
            links (List[GitLabIssueLink]): The links of the issue.
            kind (BoardItemKind): The kind of the issue.

        Returns:
            Optional[str]: The roadmap ID of its epic, else of the first related issue of a higher kind, else ``None``.
        """
        if issue.epic is not None:
            from_epic = self.roadmap_id(issue.epic.title)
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

    def _blocked_by(self, issue: GitLabIssue, links: List[GitLabIssueLink]) -> List[str]:
        """Return the roadmap IDs of the issues that block an issue.

        Args:
            issue (GitLabIssue): The issue.
            links (List[GitLabIssueLink]): The links of the issue.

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

    def fingerprint_of(self, issue: GitLabIssue) -> Optional[str]:
        """Return the fingerprint written on a line of the description of an issue.

        Args:
            issue (GitLabIssue): The issue.

        Returns:
            Optional[str]: The fingerprint, or ``None``.
        """
        pattern = compile_pattern(self.FINGERPRINT_PATTERN)
        for line in (issue.description or "").splitlines():
            found = pattern.match(line.rstrip())
            if found:
                self.logger.debug("Found a fingerprint in a description.")
                return found.group(1)
        return None

    def account_of(self, user: GitLabUser) -> ToolAccount:
        """Return a GitLab user as an account.

        Args:
            user (GitLabUser): The user.

        Returns:
            ToolAccount: The account, shown by its username when the user has no name.
        """
        return ToolAccount(id=user.username, display_name=user.name or user.username)

    def column_of(self, issue: GitLabIssue) -> Optional[TicketState]:
        """Return the state of the column that holds an issue.

        Args:
            issue (GitLabIssue): The issue.

        Returns:
            Optional[TicketState]: ``None`` without a mapping, ``DONE`` for a closed issue, else the first state whose
                column is one of its labels, else the state of the open list.
        """
        if self.mapping is None:
            self.logger.debug("No column mapping: a GitLab issue has no column.")
            return None
        if issue.state == "closed":
            self.logger.debug("A closed GitLab issue is done.")
            return TicketState.DONE
        for state in ColumnMapping.STATES:
            if self.mapping.column_for(state) in issue.labels:
                return state
        self.logger.debug("A GitLab issue has no column label: it is in the open list.")
        return self.mapping.state_of(self.OPEN_COLUMN)

    def stale_columns(self, issue: GitLabIssue, column: str) -> List[str]:
        """Return the labels to remove when an issue enters a column.

        Args:
            issue (GitLabIssue): The issue.
            column (str): The column it enters.

        Returns:
            List[str]: The labels, in order, that are another mapped column or share the scope of the column.
        """
        mapped = (
            {self.mapping.column_for(state) for state in ColumnMapping.STATES} if self.mapping is not None else set()
        )
        scope = column.rpartition(self.SCOPE_SEPARATOR)[0] if self.SCOPE_SEPARATOR in column else None
        stale: List[str] = []
        for label in issue.labels:
            if label == column:
                continue
            same_scope = scope is not None and label.rpartition(self.SCOPE_SEPARATOR)[0] == scope
            if label in mapped or same_scope:
                stale.append(label)
        self.logger.debug("Found %d stale columns.", len(stale))
        return stale

    def read(self, issue: GitLabIssue, links: List[GitLabIssueLink]) -> Optional[BoardItem]:
        """Read one issue as a board item.

        Args:
            issue (GitLabIssue): The issue.
            links (List[GitLabIssueLink]): The links of the issue.

        Returns:
            Optional[BoardItem]: The item, or ``None`` for an issue with no roadmap ID or with a fingerprint.
        """
        roadmap_id = self.roadmap_id(issue.title)
        if roadmap_id is None:
            self.logger.debug("Skipped GitLab issue %s: its title opens with no roadmap ID.", issue.iid)
            return None
        if self.fingerprint_of(issue) is not None:
            self.logger.debug("Skipped GitLab issue %s: it carries a fingerprint.", issue.iid)
            return None
        kind = self.kind_of(roadmap_id)
        item = BoardItem(
            roadmap_id=roadmap_id,
            kind=kind,
            title=issue.title,
            tool_id=str(issue.iid),
            url=issue.web_url,
            parent=self._parent(issue, links, kind),
            blocked_by=self._blocked_by(issue, links),
            column=self.column_of(issue),
            closed=issue.state == "closed",
            assignee=self._assignee(issue),
            milestone=self._milestone(issue),
            pull_request=None,
            labels=list(issue.labels),
        )
        self.logger.debug("Read GitLab issue %s as %s.", issue.iid, roadmap_id)
        return item
