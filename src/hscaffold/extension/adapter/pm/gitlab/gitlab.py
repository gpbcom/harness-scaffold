from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, NoReturn, Optional, Tuple, Type, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.board.board import GitLabIssueBoard
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.link.link import GitLabIssueLinks
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolClaimedError,
    SEProjectToolColumnError,
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class GitLabIssueAdapter(ProjectToolAdapter):
    """The project-management interface (I-T04-01) on GitLab issues and boards, one project and its board.

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``gitlab``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What GitLab does natively.
        TOKEN_SCOPES (ClassVar[Dict[str, Tuple[str, ...]]]): The token scopes each feature needs.
        FINGERPRINT_MARKER (ClassVar[str]): The last line of a filed issue, which holds its fingerprint.
        SELF_LINK (ClassVar[str]): The name given to a link of an item to itself, which is not made.
        ISSUE_QUERY (ClassVar[Dict[str, str]]): The query that lists every issue, oldest first.
        client (GitLabIssueClient): The client of the GitLab REST API.
        reader (GitLabIssueReader): Reads an issue as a board item.
        board (GitLabIssueBoard): The issue board of the project, its lists and its labels.
        links (GitLabIssueLinks): The links between issues.
        logger (Logger): Logger of the adapter.

    Notes:
        - **The token is never logged or returned**: the client holds it.
        - The issues are listed in full and searched here, never with GitLab's search parameter, which does not match a
          part of a title shorter than three characters, such as ``P4``.
        - ``ensure_project`` finds or creates one list per mapped column, so a run stopped half-way is completed by the
          next one.
        - **No write sends ``assignee_ids`` but ``assign`` and ``unassign``**, so a move, a close and an update keep the
          assignee a person set.
    """

    ID: ClassVar[str] = "gitlab"
    DISPLAY_NAME: ClassVar[str] = "GitLab issues and boards"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {
            PmCapability.ASSIGNEES,
            PmCapability.BLOCKED_BY_LINKS,
            PmCapability.LABELS,
            PmCapability.MILESTONES,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        }
    )
    TOKEN_SCOPES: ClassVar[Dict[str, Tuple[str, ...]]] = {"board": ("api",), "epics": ("api",), "issues": ("api",)}
    FINGERPRINT_MARKER: ClassVar[str] = "<!-- hscaffold-fingerprint: {fingerprint} -->"
    SELF_LINK: ClassVar[str] = "none"
    ISSUE_QUERY: ClassVar[Dict[str, str]] = {"state": "all", "order_by": "created_at", "sort": "asc"}

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        client: Optional[GitLabIssueClient] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter, which makes no call and reads no credential.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            client (Optional[GitLabIssueClient]): The client, one on the site and project of the configuration when
                ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        site = project.site if project is not None else None
        path = project.project if project is not None else None
        self.client = client if client else GitLabIssueClient(site, path)
        self.reader = GitLabIssueReader(mapping)
        self.board = GitLabIssueBoard(self.client)
        self.links = GitLabIssueLinks(self.client, self.reader)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, error_class: Type[SEProjectToolError], operation: str, cause: str, action: str) -> NoReturn:
        """Log and raise the error of a failed operation.

        Args:
            error_class (Type[SEProjectToolError]): The class of the error.
            operation (str): The operation that failed.
            cause (str): Why it failed.
            action (str): What the person can do.

        Raises:
            SEProjectToolError: Always, of the given class.
        """
        self.logger.error("GitLab cannot do %s.", operation)
        raise self._error(error_class, operation, cause, action)

    def _object(self, operation: str, value: JsonValue) -> Dict[str, JsonValue]:
        """Return an answer as an object.

        Args:
            operation (str): The operation that asked.
            value (JsonValue): The answer.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEProjectToolRefusedError: If the answer is not an object.
        """
        self.logger.debug("Checking that the answer of %s is an object.", operation)
        if isinstance(value, dict):
            return value
        return self._fail(
            SEProjectToolRefusedError,
            operation,
            f"GitLab answered {operation} with something that is not an object.",
            "Check project-management.site, then try again.",
        )

    def _number(self, operation: str, entry: Dict[str, JsonValue]) -> int:
        """Return the numeric id of an object.

        Args:
            operation (str): The operation that asked.
            entry (Dict[str, JsonValue]): The object.

        Returns:
            int: The id.

        Raises:
            SEProjectToolRefusedError: If the id is not an integer.
        """
        identifier = entry.get("id")
        if isinstance(identifier, int) and not isinstance(identifier, bool):
            self.logger.debug("Read the id of an object for %s.", operation)
            return identifier
        return self._fail(
            SEProjectToolRefusedError,
            operation,
            f"GitLab answered {operation} with an object that has no numeric id.",
            "Check project-management.site, then try again.",
        )

    def _issue(self, operation: str, tool_id: str) -> Dict[str, JsonValue]:
        """Read one issue.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The number of the issue.

        Returns:
            Dict[str, JsonValue]: The issue.
        """
        path = self.client.issue_path(operation, tool_id)
        self.logger.debug("Reading issue %s for %s.", tool_id, operation)
        return self._object(operation, self.client.request(operation, "GET", path))

    def _read(self, operation: str, issue: Dict[str, JsonValue]) -> BoardItem:
        """Read an issue and its links as a board item.

        Args:
            operation (str): The operation that asked.
            issue (Dict[str, JsonValue]): The issue.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: If the title opens with no roadmap ID, or the issue is a filed one.
        """
        tool_id = str(issue.get("iid"))
        item = self.reader.read(issue, self.links.of_issue(operation, tool_id))
        if item is None:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                f"The GitLab issue {tool_id} has a title that opens with no roadmap ID, or is a filed issue.",
                "Title the issue after its roadmap ID.",
            )
        self.logger.debug("Read issue %s as %s.", tool_id, item.roadmap_id)
        return item

    def _put(self, operation: str, tool_id: str, body: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Write one issue.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The number of the issue.
            body (Dict[str, JsonValue]): The fields to write.

        Returns:
            Dict[str, JsonValue]: The issue after the write.
        """
        path = self.client.issue_path(operation, tool_id)
        self.logger.debug("Writing issue %s for %s.", tool_id, operation)
        return self._object(operation, self.client.request(operation, "PUT", path, body=body))

    def _apply(
        self, operation: str, tool_id: str, issue: Dict[str, JsonValue], body: Dict[str, JsonValue]
    ) -> BoardItem:
        """Write the changes to an issue, with no call when there is none.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The number of the issue.
            issue (Dict[str, JsonValue]): The issue as it is.
            body (Dict[str, JsonValue]): The changes.

        Returns:
            BoardItem: The item after the write.
        """
        if not body:
            self.logger.debug("Issue %s has nothing to change for %s.", tool_id, operation)
            return self._read(operation, issue)
        written = self._put(operation, tool_id, body)
        self.logger.info("Wrote issue %s for %s.", tool_id, operation)
        return self._read(operation, written)

    def _labelled(self, column: str) -> List[str]:
        """Return the label that holds a column, none for GitLab's built-in lists.

        Args:
            column (str): The column.

        Returns:
            List[str]: The column, or nothing for ``Open`` and ``Closed``.
        """
        built_in = column in (GitLabIssueReader.OPEN_COLUMN, GitLabIssueReader.CLOSED_COLUMN)
        self.logger.debug("Column %s is a label: %s.", column, not built_in)
        return [] if built_in else [column]

    def _backlog(self) -> List[str]:
        """Return the label of the backlog column.

        Returns:
            List[str]: The label, nothing without a mapping or for the ``Open`` list.
        """
        if self.mapping is None:
            self.logger.debug("No column mapping, so no backlog label.")
            return []
        return self._labelled(self.mapping.column_for(TicketState.BACKLOG))

    def _text_of(self, labels: List[str]) -> str:
        """Join labels as GitLab takes them.

        Args:
            labels (List[str]): The labels.

        Returns:
            str: The labels, comma-separated.
        """
        return ",".join(labels)

    def _issues(self, operation: str) -> List[Dict[str, JsonValue]]:
        """List every issue of the project, page after page.

        Args:
            operation (str): The operation that asked.

        Returns:
            List[Dict[str, JsonValue]]: The issues, opened and closed, oldest first.
        """
        path = self.client.project_path(operation, "/issues")
        issues = self.client.get_all(operation, path, dict(self.ISSUE_QUERY))
        self.logger.debug("Read %d issues for %s.", len(issues), operation)
        return issues

    def _milestone_of(self, operation: str, name: str) -> Optional[Dict[str, JsonValue]]:
        """Find the milestone of a title.

        Args:
            operation (str): The operation that asked.
            name (str): The title.

        Returns:
            Optional[Dict[str, JsonValue]]: The milestone, or ``None``.
        """
        path = self.client.project_path(operation, "/milestones")
        for milestone in self.client.get_all(operation, path, {"title": name}):
            if milestone.get("title") == name:
                return milestone
        self.logger.debug("The project has no milestone %s.", name)
        return None

    def _milestone_id(self, operation: str, name: str) -> int:
        """Return the id of a milestone, creating it once.

        Args:
            operation (str): The operation that asked.
            name (str): The title.

        Returns:
            int: The id.
        """
        found = self._milestone_of(operation, name)
        if found is not None:
            return self._number(operation, found)
        path = self.client.project_path(operation, "/milestones")
        created = self._object(operation, self.client.request(operation, "POST", path, body={"title": name}))
        self.logger.info("Created the GitLab milestone %s.", name)
        return self._number(operation, created)

    def _user(self, operation: str, username: str) -> Optional[Dict[str, JsonValue]]:
        """Find the active user of a username.

        Args:
            operation (str): The operation that asked.
            username (str): The username, without ``@``.

        Returns:
            Optional[Dict[str, JsonValue]]: The user, or ``None`` when there is none or it is not active.
        """
        users = self.client.request(operation, "GET", "/users", query={"username": username})
        for user in users if isinstance(users, list) else []:
            if not isinstance(user, dict) or user.get("state") != "active":
                continue
            if str(user.get("username")).lower() == username.lower():
                return user
        self.logger.debug("No active GitLab user has the username %s.", username)
        return None

    def _missing(self, operation: str, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is no column of the board.

        Args:
            operation (str): The operation that asked.
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states, in board order.
        """
        columns = self.board.columns(operation)
        missing: List[TicketState] = []
        for state in ColumnMapping.STATES:
            column = mapping.column_for(state)
            if column not in columns:
                self.logger.warning("The %s state maps to %s, which is no column of the board.", state.value, column)
                missing.append(state)
        return missing

    def _scopes(self) -> Optional[List[str]]:
        """Read the scopes of the token.

        Returns:
            Optional[List[str]]: The scopes, or ``None`` when GitLab does not give them.
        """
        try:
            answer = self.client.request("check_access", "GET", "/personal_access_tokens/self")
        except (SEProjectToolRefusedError, SEProjectToolUnauthorizedError):
            self.logger.debug("GitLab does not give the scopes of the token.")
            return None
        scopes = answer.get("scopes") if isinstance(answer, dict) else None
        if not isinstance(scopes, list):
            return None
        return [scope for scope in scopes if isinstance(scope, str)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the user the token belongs to, and the scopes of the token.

        Returns:
            Union[AccessCheck, Degradation]: The user, with the scopes granted and needed, a degradation when GitLab
                does not give the scopes.

        Raises:
            SEProjectToolUnauthorizedError: When GitLab refuses the token.
        """
        user = self._object("check_access", self.client.request("check_access", "GET", "/user"))
        account = self.reader.account_of(user)
        if account is None:
            self._fail(
                SEProjectToolRefusedError,
                "check_access",
                "GitLab answered the user of the token with no username.",
                "Check project-management.site, then try again.",
            )
        needed = sorted({scope for scopes in self.TOKEN_SCOPES.values() for scope in scopes})
        granted = self._scopes()
        if granted is None:
            return self._degrade(
                "check_access",
                "GitLab does not give the scopes of the token",
                f"Give the token the scopes {', '.join(needed)}.",
            )
        self.logger.info("Checked the access of GitLab user %s.", account.id)
        return AccessCheck(account=account, granted=granted, needed=needed)

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the board of the project, with one list per mapped column, or create it.

        Returns:
            Union[ProjectBoard, Degradation]: The board.

        Raises:
            SEProjectToolRefusedError: If GitLab has no such project.
        """
        details = self.client.details("ensure_project")
        configured = self.project.project.strip() if self.project is not None and self.project.project else ""
        known = (str(details.get("path_with_namespace")).lower(), str(details.get("id")))
        if configured and configured.lower() not in known:
            self._fail(
                SEProjectToolRefusedError,
                "ensure_project",
                f"No GitLab project is named {configured!r}.",
                "Set project-management.project to the path of a GitLab project.",
            )
        board = self.board.ensure("ensure_project", self.mapping)
        self.logger.info("Found the GitLab board of %s.", configured or "the project")
        return board

    def columns(self) -> Union[List[str], Degradation]:
        """List the columns of the board, creating nothing.

        Returns:
            Union[List[str], Degradation]: ``Open``, the lists by position, then ``Closed``.
        """
        names = self.board.columns("columns")
        self.logger.debug("The board has %d columns.", len(names))
        return names

    def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is no column of the board, creating nothing.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing.
        """
        return self._missing("check_columns", mapping)

    def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        """Create one issue, unless one whose title opens with the roadmap ID exists.

        Args:
            kind (BoardItemKind): The kind of item, each of which is one issue.
            roadmap_id (str): The roadmap ID.
            title (str): The title, which gets the ID in front when it opens without it.
            body (str): The description.
            labels (List[str]): The labels.
            milestone (Optional[str]): The milestone, created once when GitLab lacks it.

        Returns:
            Union[BoardItem, Degradation]: The item, the existing one when there is one.
        """
        for existing in self._issues("create_item"):
            found = existing.get("title")
            same = isinstance(found, str) and self.reader.roadmap_id(found) == roadmap_id
            if same and self.reader.fingerprint_of(existing) is None:
                self.logger.info("Found the existing issue of %s.", roadmap_id)
                return self._read("create_item", existing)
        name = title if self.reader.roadmap_id(title) == roadmap_id else f"{roadmap_id} {title}"
        wanted = labels + [label for label in self._backlog() if label not in labels]
        payload: Dict[str, JsonValue] = {"title": name, "description": body}
        if wanted:
            self.board.ensure_labels("create_item", wanted)
            payload["labels"] = self._text_of(wanted)
        if milestone is not None:
            payload["milestone_id"] = self._milestone_id("create_item", milestone)
        path = self.client.project_path("create_item", "/issues")
        created = self._object("create_item", self.client.request("create_item", "POST", path, body=payload))
        self.logger.info("Created the %s issue of %s.", kind.value, roadmap_id)
        return self._read("create_item", created)

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        """Update the title, the description and the added labels of one issue.

        Args:
            tool_id (str): The number of the issue.
            title (str): The title, which gets its ID back when it opens without it.
            body (str): The description.
            labels (List[str]): The labels to add, none is removed.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        item = self._read("update_item", self._issue("update_item", tool_id))
        current = item.roadmap_id
        name = title if self.reader.roadmap_id(title) or current is None else f"{current} {title}"
        payload: Dict[str, JsonValue] = {"title": name, "description": body}
        if labels:
            self.board.ensure_labels("update_item", labels)
            payload["add_labels"] = self._text_of(labels)
        written = self._put("update_item", tool_id, payload)
        self.logger.info("Updated issue %s.", tool_id)
        return self._read("update_item", written)

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one issue as an item.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolRefusedError: If the issue has no roadmap ID, or is a filed one.
        """
        item = self._read("read_item", self._issue("read_item", tool_id))
        self.logger.debug("Read issue %s.", tool_id)
        return item

    def list_items(self) -> List[BoardItem]:
        """List the issues that have a roadmap ID, leaving out the filed ones.

        Returns:
            List[BoardItem]: The items, with their links read.
        """
        items: List[BoardItem] = []
        for issue in self._issues("list_items"):
            if self.reader.read(issue, []) is None:
                continue
            items.append(self._read("list_items", issue))
        self.logger.debug("Listed %d items.", len(items))
        return items

    def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two issues, with ``relates_to`` when GitLab has no such link.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The number of the issue the link starts from.
            to_id (str): The number of the issue the link points to.

        Returns:
            Union[ItemLink, Degradation]: The link, with ``exact`` false for the closest equivalent.
        """
        if from_id == to_id:
            self.logger.warning("Issue %s cannot be linked to itself.", from_id)
            return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=self.SELF_LINK, exact=False)
        match kind:
            case LinkKind.PARENT:
                return self.links.parent(from_id, to_id)
            case LinkKind.BLOCKED_BY:
                return self.links.blocked_by(from_id, to_id)

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move one issue to the column of a state, in one write.

        Args:
            tool_id (str): The number of the issue.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolColumnError: If there is no mapping, or the column is no column of the board.

        Notes:
            - The label of the column replaces the other column labels, ``Done`` closes the issue, and any other
              state reopens a closed one.
            - **The assignee is never sent.**
        """
        if self.mapping is None:
            self._fail(
                SEProjectToolColumnError,
                "move_item",
                "No column mapping is set.",
                "Map the columns in harness.yaml.",
            )
        column = self.mapping.column_for(state)
        if column not in self.board.columns("move_item"):
            self._fail(
                SEProjectToolColumnError,
                "move_item",
                f"The {state.value} state maps to {column}, which is no column of the board.",
                "Map the state to a column of the board.",
            )
        issue = self._issue("move_item", tool_id)
        self._read("move_item", issue)
        body: Dict[str, JsonValue] = {}
        if self._labelled(column):
            body["add_labels"] = column
        stale = self.reader.stale_columns(issue, column)
        if stale:
            body["remove_labels"] = self._text_of(stale)
        closed = issue.get("state") == "closed"
        if state == TicketState.DONE and not closed:
            body["state_event"] = "close"
        elif state != TicketState.DONE and closed:
            body["state_event"] = "reopen"
        item = self._apply("move_item", tool_id, issue, body)
        self.logger.info("Moved issue %s to %s.", tool_id, column)
        return item

    def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one issue, keeping its assignee.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item, closed.

        Raises:
            SEProjectToolRefusedError: If the issue has no roadmap ID, or is a filed one.
        """
        issue = self._issue("close_item", tool_id)
        self._read("close_item", issue)
        body: Dict[str, JsonValue] = {}
        if issue.get("state") != "closed":
            body["state_event"] = "close"
        if self.mapping is not None:
            done = self.mapping.column_for(TicketState.DONE)
            if self._labelled(done) and done in self.board.columns("close_item"):
                body["add_labels"] = done
                stale = self.reader.stale_columns(issue, done)
                if stale:
                    body["remove_labels"] = self._text_of(stale)
        item = self._apply("close_item", tool_id, issue, body)
        self.logger.info("Closed issue %s.", tool_id)
        return item

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create a milestone unless one has that title.

        Args:
            name (str): The title.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        self._milestone_id("ensure_milestone", name)
        self.logger.debug("The milestone %s is there.", name)
        return None

    def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close a milestone, once.

        Args:
            name (str): The title.

        Returns:
            Optional[Degradation]: Always ``None``.

        Raises:
            SEProjectToolRefusedError: If there is no milestone of that title.
        """
        found = self._milestone_of("close_milestone", name)
        if found is None:
            self._fail(
                SEProjectToolRefusedError,
                "close_milestone",
                f"The project has no milestone {name!r}.",
                "Give the title of a milestone of the project.",
            )
        if found.get("state") == "closed":
            self.logger.debug("The milestone %s is closed already.", name)
            return None
        path = self.client.project_path("close_milestone", f"/milestones/{self._number('close_milestone', found)}")
        self.client.request("close_milestone", "PUT", path, body={"state_event": "close"})
        self.logger.info("Closed the GitLab milestone %s.", name)
        return None

    def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the project lacks, once each.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        self.board.ensure_labels("ensure_labels", labels)
        self.logger.debug("The %d labels are there.", len(labels))
        return None

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign one issue to an account, unless another account holds it.

        Args:
            tool_id (str): The number of the issue.
            account (ToolAccount): The account, whose id is the GitLab username.

        Returns:
            Union[BoardItem, Degradation]: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: If another account holds the issue.
            SEProjectToolRefusedError: If GitLab has no active user of that username.
        """
        issue = self._issue("assign", tool_id)
        item = self._read("assign", issue)
        holder = item.assignee
        if holder is not None and holder.id.lower() == account.id.lower():
            self.logger.debug("Issue %s is held by %s already.", tool_id, account.id)
            return item
        if holder is not None:
            self._fail(
                SEProjectToolClaimedError,
                "assign",
                f"The issue {tool_id} is held by {holder.display_name} ({holder.id}).",
                "Ask the holder to release it.",
            )
        user = self._user("assign", account.id)
        if user is None:
            self._fail(
                SEProjectToolRefusedError,
                "assign",
                f"GitLab has no active user named {account.id!r}.",
                "Give the username of an active GitLab user.",
            )
        ids: List[JsonValue] = [self._number("assign", user)]
        written = self._put("assign", tool_id, {"assignee_ids": ids})
        self.logger.info("Assigned issue %s to %s.", tool_id, account.id)
        return self._read("assign", written)

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of one issue.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        ids: List[JsonValue] = [0]
        self._put("unassign", tool_id, {"assignee_ids": ids})
        self.logger.info("Unassigned issue %s.", tool_id)
        return None

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the active user of a username, a leading ``@`` ignored.

        Args:
            handle (str): The username.

        Returns:
            Optional[ToolAccount]: The account, with its handle set, ``None`` when there is none.
        """
        username = handle.strip().lstrip("@")
        user = self._user("find_account", username) if username else None
        account = self.reader.account_of(user) if user is not None else None
        if account is None:
            self.logger.warning("No active GitLab user has the username %s.", handle)
            return None
        self.logger.debug("Found the GitLab user of handle %s.", handle)
        return ToolAccount(id=account.id, display_name=account.display_name, handle=handle.strip())

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one issue, with no write when it lacks it.

        Args:
            tool_id (str): The number of the issue.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        issue = self._issue("remove_label", tool_id)
        present = issue.get("labels")
        if not isinstance(present, list) or label not in present:
            self.logger.debug("Issue %s has no label %s.", tool_id, label)
            return None
        self._put("remove_label", tool_id, {"remove_labels": label})
        self.logger.info("Removed the label %s from issue %s.", label, tool_id)
        return None

    def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one issue for a fingerprint, where one fingerprint gives one issue.

        Args:
            title (str): The title.
            body (str): The description, to which the marker is added on its last line.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint that makes the filing idempotent.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one for a known fingerprint.
        """
        for issue in self._issues("file_issue"):
            if self.reader.fingerprint_of(issue) == fingerprint:
                self.logger.info("Found the issue of fingerprint %s.", fingerprint)
                return FiledIssue(
                    tool_id=str(issue.get("iid")), url=str(issue.get("web_url")), fingerprint=fingerprint, kind=kind
                )
        wanted = labels + [label for label in self._backlog() if label not in labels]
        payload: Dict[str, JsonValue] = {
            "title": title,
            "description": body + "\n\n" + self.FINGERPRINT_MARKER.format(fingerprint=fingerprint),
        }
        if wanted:
            self.board.ensure_labels("file_issue", wanted)
            payload["labels"] = self._text_of(wanted)
        path = self.client.project_path("file_issue", "/issues")
        created = self._object("file_issue", self.client.request("file_issue", "POST", path, body=payload))
        self.logger.info("Filed the issue of fingerprint %s.", fingerprint)
        return FiledIssue(
            tool_id=str(created.get("iid")), url=str(created.get("web_url")), fingerprint=fingerprint, kind=kind
        )

    def board_url(self) -> Optional[str]:
        """Give the address of the board, with no call when no project is set and creating nothing.

        Returns:
            Optional[str]: The address, ``None`` when ``project-management.project`` is not set.
        """
        if self.project is None or not self.project.project:
            self.logger.debug("No project is set, so the board has no address.")
            return None
        return self.board.url("board_url")
