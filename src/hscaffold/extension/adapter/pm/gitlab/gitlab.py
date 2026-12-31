from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, NoReturn, Optional, Tuple, Type, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.assignee.assignee import GitLabAssignee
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
    SEProjectToolColumnError,
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.milestone.milestone import GitLabMilestone
from hscaffold.model.extension.adapter.pm.gitlab.token.token import GitLabAccessToken
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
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
        assignees (GitLabAssignee): Reads and checks the holder of an issue.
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
        self.assignees = GitLabAssignee()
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

    async def _issue(self, operation: str, tool_id: str) -> GitLabIssue:
        """Read one issue.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The number of the issue.

        Returns:
            GitLabIssue: The issue.
        """
        path = self.client.issue_path(operation, tool_id)
        self.logger.debug("Reading issue %s for %s.", tool_id, operation)
        return await self.client.request(operation, "GET", path, GitLabIssue)

    async def _read(self, operation: str, issue: GitLabIssue) -> BoardItem:
        """Read an issue and its links as a board item.

        Args:
            operation (str): The operation that asked.
            issue (GitLabIssue): The issue.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: If the title opens with no roadmap ID, or the issue is a filed one.
        """
        tool_id = str(issue.iid)
        item = self.reader.read(issue, await self.links.of_issue(operation, tool_id))
        if item is None:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                f"The GitLab issue {tool_id} has a title that opens with no roadmap ID, or is a filed issue.",
                "Title the issue after its roadmap ID.",
            )
        self.logger.debug("Read issue %s as %s.", tool_id, item.roadmap_id)
        return item

    async def _put(self, operation: str, tool_id: str, body: Dict[str, JsonValue]) -> GitLabIssue:
        """Write one issue.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The number of the issue.
            body (Dict[str, JsonValue]): The fields to write.

        Returns:
            GitLabIssue: The issue after the write.
        """
        path = self.client.issue_path(operation, tool_id)
        self.logger.debug("Writing issue %s for %s.", tool_id, operation)
        return await self.client.request(operation, "PUT", path, GitLabIssue, body=body)

    async def _apply(self, operation: str, tool_id: str, issue: GitLabIssue, body: Dict[str, JsonValue]) -> BoardItem:
        """Write the changes to an issue, with no call when there is none.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The number of the issue.
            issue (GitLabIssue): The issue as it is.
            body (Dict[str, JsonValue]): The changes.

        Returns:
            BoardItem: The item after the write.
        """
        if not body:
            self.logger.debug("Issue %s has nothing to change for %s.", tool_id, operation)
            return await self._read(operation, issue)
        written = await self._put(operation, tool_id, body)
        self.logger.info("Wrote issue %s for %s.", tool_id, operation)
        return await self._read(operation, written)

    async def _issues(self, operation: str) -> List[GitLabIssue]:
        """List every issue of the project, page after page.

        Args:
            operation (str): The operation that asked.

        Returns:
            List[GitLabIssue]: The issues, opened and closed, oldest first.
        """
        path = self.client.project_path(operation, "/issues")
        issues = await self.client.get_all(operation, path, GitLabIssue, dict(self.ISSUE_QUERY))
        self.logger.debug("Read %d issues for %s.", len(issues), operation)
        return issues

    async def _milestone_of(self, operation: str, name: str) -> Optional[GitLabMilestone]:
        """Find the milestone of a title.

        Args:
            operation (str): The operation that asked.
            name (str): The title.

        Returns:
            Optional[GitLabMilestone]: The milestone, or ``None``.
        """
        path = self.client.project_path(operation, "/milestones")
        for milestone in await self.client.get_all(operation, path, GitLabMilestone, {"title": name}):
            if milestone.title == name:
                return milestone
        self.logger.debug("The project has no milestone %s.", name)
        return None

    async def _milestone_id(self, operation: str, name: str) -> int:
        """Return the id of a milestone, creating it once.

        Args:
            operation (str): The operation that asked.
            name (str): The title.

        Returns:
            int: The id.
        """
        found = await self._milestone_of(operation, name)
        if found is not None:
            return found.id
        path = self.client.project_path(operation, "/milestones")
        created = await self.client.request(operation, "POST", path, GitLabMilestone, body={"title": name})
        self.logger.info("Created the GitLab milestone %s.", name)
        return created.id

    async def _user(self, operation: str, username: str) -> Optional[GitLabUser]:
        """Find the active user of a username.

        Args:
            operation (str): The operation that asked.
            username (str): The username, without ``@``.

        Returns:
            Optional[GitLabUser]: The user, or ``None`` when there is none or it is not active.
        """
        for user in await self.client.get_all(operation, "/users", GitLabUser, {"username": username}):
            if user.state == "active" and user.username.lower() == username.lower():
                return user
        self.logger.debug("No active GitLab user has the username %s.", username)
        return None

    async def _missing(self, operation: str, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is no column of the board.

        Args:
            operation (str): The operation that asked.
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states, in board order.
        """
        columns = await self.board.columns(operation)
        missing: List[TicketState] = []
        for state in ColumnMapping.STATES:
            column = mapping.column_for(state)
            if column not in columns:
                self.logger.warning("The %s state maps to %s, which is no column of the board.", state.value, column)
                missing.append(state)
        return missing

    async def _scopes(self) -> Optional[List[str]]:
        """Read the scopes of the token.

        Returns:
            Optional[List[str]]: The scopes, or ``None`` when GitLab does not give them.
        """
        try:
            token = await self.client.request("check_access", "GET", "/personal_access_tokens/self", GitLabAccessToken)
        except (SEProjectToolRefusedError, SEProjectToolUnauthorizedError):
            self.logger.debug("GitLab does not give the scopes of the token.")
            return None
        return token.scopes

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Give the address of the board from what has been read, with no call and creating nothing.

        Returns:
            Optional[str]: The address, ``None`` when ``project-management.project`` is not set, or while the project
                has not been read, by ``ensure_project`` for instance.
        """
        if self.project is None or not self.project.project:
            self.logger.debug("No project is set, so the board has no address.")
            return None
        return self.board.address()

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the user the token belongs to, and the scopes of the token.

        Returns:
            Union[AccessCheck, Degradation]: The user, with the scopes granted and needed, a degradation when GitLab
                does not give the scopes.

        Raises:
            SEProjectToolUnauthorizedError: When GitLab refuses the token.
        """
        user = await self.client.request("check_access", "GET", "/user", GitLabUser)
        account = self.reader.account_of(user)
        needed = sorted({scope for scopes in self.TOKEN_SCOPES.values() for scope in scopes})
        granted = await self._scopes()
        if granted is None:
            return self._degrade(
                "check_access",
                "GitLab does not give the scopes of the token",
                f"Give the token the scopes {', '.join(needed)}.",
            )
        self.logger.info("Checked the access of GitLab user %s.", account.id)
        return AccessCheck(account=account, granted=granted, needed=needed)

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the board of the project, with one list per mapped column, or create it.

        Returns:
            Union[ProjectBoard, Degradation]: The board.

        Raises:
            SEProjectToolRefusedError: If GitLab has no such project.
        """
        details = await self.client.details("ensure_project")
        configured = self.project.project.strip() if self.project is not None and self.project.project else ""
        known = (details.path_with_namespace.lower(), str(details.id))
        if configured and configured.lower() not in known:
            self._fail(
                SEProjectToolRefusedError,
                "ensure_project",
                f"No GitLab project is named {configured!r}.",
                "Set project-management.project to the path of a GitLab project.",
            )
        board = await self.board.ensure("ensure_project", self.mapping)
        self.logger.info("Found the GitLab board of %s.", configured or "the project")
        return board

    async def columns(self) -> Union[List[str], Degradation]:
        """List the columns of the board, creating nothing.

        Returns:
            Union[List[str], Degradation]: ``Open``, the lists by position, then ``Closed``.
        """
        names = await self.board.columns("columns")
        self.logger.debug("The board has %d columns.", len(names))
        return names

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is no column of the board, creating nothing.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing.
        """
        return await self._missing("check_columns", mapping)

    async def create_item(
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
        for existing in await self._issues("create_item"):
            same = self.reader.roadmap_id(existing.title) == roadmap_id
            if same and self.reader.fingerprint_of(existing) is None:
                self.logger.info("Found the existing issue of %s.", roadmap_id)
                return await self._read("create_item", existing)
        name = title if self.reader.roadmap_id(title) == roadmap_id else f"{roadmap_id} {title}"
        wanted = labels + [label for label in self._backlog() if label not in labels]
        payload: Dict[str, JsonValue] = {"title": name, "description": body}
        if wanted:
            await self.board.ensure_labels("create_item", wanted)
            payload["labels"] = self._text_of(wanted)
        if milestone is not None:
            payload["milestone_id"] = await self._milestone_id("create_item", milestone)
        path = self.client.project_path("create_item", "/issues")
        created = await self.client.request("create_item", "POST", path, GitLabIssue, body=payload)
        self.logger.info("Created the %s issue of %s.", kind.value, roadmap_id)
        return await self._read("create_item", created)

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Update the title, the description and the added labels of one issue.

        Args:
            tool_id (str): The number of the issue.
            title (str): The title, which gets its ID back when it opens without it.
            body (str): The description.
            labels (List[str]): The labels to add, none is removed.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        item = await self._read("update_item", await self._issue("update_item", tool_id))
        current = item.roadmap_id
        name = title if self.reader.roadmap_id(title) or current is None else f"{current} {title}"
        payload: Dict[str, JsonValue] = {"title": name, "description": body}
        if labels:
            await self.board.ensure_labels("update_item", labels)
            payload["add_labels"] = self._text_of(labels)
        written = await self._put("update_item", tool_id, payload)
        self.logger.info("Updated issue %s.", tool_id)
        return await self._read("update_item", written)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one issue as an item.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolRefusedError: If the issue has no roadmap ID, or is a filed one.
        """
        item = await self._read("read_item", await self._issue("read_item", tool_id))
        self.logger.debug("Read issue %s.", tool_id)
        return item

    async def list_items(self) -> List[BoardItem]:
        """List the issues that have a roadmap ID, leaving out the filed ones.

        Returns:
            List[BoardItem]: The items, with their links read.
        """
        items: List[BoardItem] = []
        for issue in await self._issues("list_items"):
            if self.reader.read(issue, []) is None:
                continue
            items.append(await self._read("list_items", issue))
        self.logger.debug("Listed %d items.", len(items))
        return items

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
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
                return await self.links.parent(from_id, to_id)
            case LinkKind.BLOCKED_BY:
                return await self.links.blocked_by(from_id, to_id)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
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
        if column not in await self.board.columns("move_item"):
            self._fail(
                SEProjectToolColumnError,
                "move_item",
                f"The {state.value} state maps to {column}, which is no column of the board.",
                "Map the state to a column of the board.",
            )
        issue = await self._issue("move_item", tool_id)
        await self._read("move_item", issue)
        body: Dict[str, JsonValue] = {}
        if self._labelled(column):
            body["add_labels"] = column
        stale = self.reader.stale_columns(issue, column)
        if stale:
            body["remove_labels"] = self._text_of(stale)
        closed = issue.state == "closed"
        if state == TicketState.DONE and not closed:
            body["state_event"] = "close"
        elif state != TicketState.DONE and closed:
            body["state_event"] = "reopen"
        item = await self._apply("move_item", tool_id, issue, body)
        self.logger.info("Moved issue %s to %s.", tool_id, column)
        return item

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one issue, keeping its assignee.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item, closed.

        Raises:
            SEProjectToolRefusedError: If the issue has no roadmap ID, or is a filed one.
        """
        issue = await self._issue("close_item", tool_id)
        await self._read("close_item", issue)
        body: Dict[str, JsonValue] = {}
        if issue.state != "closed":
            body["state_event"] = "close"
        if self.mapping is not None:
            done = self.mapping.column_for(TicketState.DONE)
            if self._labelled(done) and done in await self.board.columns("close_item"):
                body["add_labels"] = done
                stale = self.reader.stale_columns(issue, done)
                if stale:
                    body["remove_labels"] = self._text_of(stale)
        item = await self._apply("close_item", tool_id, issue, body)
        self.logger.info("Closed issue %s.", tool_id)
        return item

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create a milestone unless one has that title.

        Args:
            name (str): The title.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        await self._milestone_id("ensure_milestone", name)
        self.logger.debug("The milestone %s is there.", name)
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close a milestone, once.

        Args:
            name (str): The title.

        Returns:
            Optional[Degradation]: Always ``None``.

        Raises:
            SEProjectToolRefusedError: If there is no milestone of that title.
        """
        found = await self._milestone_of("close_milestone", name)
        if found is None:
            self._fail(
                SEProjectToolRefusedError,
                "close_milestone",
                f"The project has no milestone {name!r}.",
                "Give the title of a milestone of the project.",
            )
        if found.state == "closed":
            self.logger.debug("The milestone %s is closed already.", name)
            return None
        path = self.client.project_path("close_milestone", f"/milestones/{found.id}")
        await self.client.send("close_milestone", "PUT", path, body={"state_event": "close"})
        self.logger.info("Closed the GitLab milestone %s.", name)
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the project lacks, once each.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        await self.board.ensure_labels("ensure_labels", labels)
        self.logger.debug("The %d labels are there.", len(labels))
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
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
        issue = await self._issue("assign", tool_id)
        holder = self.reader.account_of(issue.assignees[0]) if issue.assignees else None
        if self.assignees.check("assign", tool_id, holder, account):
            return await self._read("assign", issue)
        user = await self._user("assign", account.id)
        if user is None:
            self._fail(
                SEProjectToolRefusedError,
                "assign",
                f"GitLab has no active user named {account.id!r}.",
                "Give the username of an active GitLab user.",
            )
        ids: List[JsonValue] = [user.id]
        written = await self._put("assign", tool_id, {"assignee_ids": ids})
        self.logger.info("Assigned issue %s to %s.", tool_id, account.id)
        return await self._read("assign", written)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of one issue.

        Args:
            tool_id (str): The number of the issue.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        ids: List[JsonValue] = [0]
        await self._put("unassign", tool_id, {"assignee_ids": ids})
        self.logger.info("Unassigned issue %s.", tool_id)
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the active user of a username, a leading ``@`` ignored.

        Args:
            handle (str): The username.

        Returns:
            Optional[ToolAccount]: The account, with its handle set, ``None`` when there is none.
        """
        username = handle.strip().lstrip("@")
        user = await self._user("find_account", username) if username else None
        if user is None:
            self.logger.warning("No active GitLab user has the username %s.", handle)
            return None
        account = self.reader.account_of(user)
        self.logger.debug("Found the GitLab user of handle %s.", handle)
        return ToolAccount(id=account.id, display_name=account.display_name, handle=handle.strip())

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one issue, with no write when it lacks it.

        Args:
            tool_id (str): The number of the issue.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        issue = await self._issue("remove_label", tool_id)
        if label not in issue.labels:
            self.logger.debug("Issue %s has no label %s.", tool_id, label)
            return None
        await self._put("remove_label", tool_id, {"remove_labels": label})
        self.logger.info("Removed the label %s from issue %s.", label, tool_id)
        return None

    async def file_issue(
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
        for issue in await self._issues("file_issue"):
            if self.reader.fingerprint_of(issue) == fingerprint:
                self.logger.info("Found the issue of fingerprint %s.", fingerprint)
                return FiledIssue(tool_id=str(issue.iid), url=issue.web_url, fingerprint=fingerprint, kind=kind)
        wanted = labels + [label for label in self._backlog() if label not in labels]
        payload: Dict[str, JsonValue] = {
            "title": title,
            "description": body + "\n\n" + self.FINGERPRINT_MARKER.format(fingerprint=fingerprint),
        }
        if wanted:
            await self.board.ensure_labels("file_issue", wanted)
            payload["labels"] = self._text_of(wanted)
        path = self.client.project_path("file_issue", "/issues")
        created = await self.client.request("file_issue", "POST", path, GitLabIssue, body=payload)
        self.logger.info("Filed the issue of fingerprint %s.", fingerprint)
        return FiledIssue(tool_id=str(created.iid), url=created.web_url, fingerprint=fingerprint, kind=kind)
