from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union
from urllib.parse import urlparse

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.github.assignee.assignee import GitHubAssignee
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.credential.enums import CredentialName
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
    SEProjectToolRefusedError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class GitHubProjectAdapter(ProjectToolAdapter):
    """The GitHub Projects adapter, on the GitHub GraphQL API (REQ-T04-02).

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``github-projects``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What GitHub does natively.
        CREDENTIAL (ClassVar[CredentialName]): The credential that holds the token.
        TOKEN_SCOPES (ClassVar[Dict[str, Tuple[str, ...]]]): The scopes each feature needs.
        STATUS_FIELD (ClassVar[str]): The single-select field that holds the columns.
        LABEL_COLOUR (ClassVar[str]): The colour of a label the adapter creates.
        MILESTONE_PAGE (ClassVar[int]): The milestones asked for per page, read page after page.
        COMMENTS_PAGE (ClassVar[int]): The comments of an issue asked for per page, read page after page.
        KIND_MARKER (ClassVar[str]): The body line that records the kind of an item.
        FINGERPRINT_MARKER (ClassVar[str]): The body line that records the fingerprint of a filed issue.
        TASK_LINE (ClassVar[str]): The body line of a child in a task list.
        BLOCKED_LINE (ClassVar[str]): The body line of a prerequisite.
        HOSTS (ClassVar[Tuple[str, ...]]): The hosts served by the public API address.
        client (Optional[GitHubApiClient]): The API client, built at first use when none is given.
        board (Optional[ProjectBoard]): The project, cached once found.
        status_field (Optional[str]): The id of the Status field of the project.
        options (Dict[str, str]): The ids of the Status options, by name.
        repository_id (Optional[str]): The node id of the repository, cached once read.
        owner_id (Optional[str]): The node id of the repository's owner, cached once read.
        assignees (GitHubAssignee): Reads and checks the holder of an issue.
        logger (Logger): Logger of the adapter.

    Notes:
        - ``tool_id`` is the GraphQL node id of the issue.
        - **The assignee is never touched** by ``update_item``, ``move_item``, ``close_item`` and ``link``.
        - A move sends at most three requests: ``Projects`` the first time, ``Issue`` and ``SetStatus``.
        - The token never appears in a return value, a log line or an error.
    """

    ID: ClassVar[str] = "github-projects"
    DISPLAY_NAME: ClassVar[str] = "GitHub Projects"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {
            PmCapability.ASSIGNEES,
            PmCapability.LABELS,
            PmCapability.MILESTONES,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        }
    )
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITHUB
    TOKEN_SCOPES: ClassVar[Dict[str, Tuple[str, ...]]] = {"board": ("project",), "issues": ("repo",)}
    STATUS_FIELD: ClassVar[str] = "Status"
    LABEL_COLOUR: ClassVar[str] = "ededed"
    MILESTONE_PAGE: ClassVar[int] = 100
    COMMENTS_PAGE: ClassVar[int] = 100
    KIND_MARKER: ClassVar[str] = "<!-- hscaffold-kind: {kind} -->"
    FINGERPRINT_MARKER: ClassVar[str] = "<!-- hscaffold-fingerprint: {fingerprint} -->"
    TASK_LINE: ClassVar[str] = "- [ ] #{number} {roadmap_id}"
    BLOCKED_LINE: ClassVar[str] = "Blocked by #{number} {roadmap_id}"
    HOSTS: ClassVar[Tuple[str, ...]] = ("github.com", "www.github.com")

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        client: Optional[GitHubApiClient] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter, which sends nothing.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            client (Optional[GitHubApiClient]): The API client, built from the site at first use when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.client = client
        self.board: Optional[ProjectBoard] = None
        self.status_field: Optional[str] = None
        self.options: Dict[str, str] = {}
        self.repository_id: Optional[str] = None
        self.owner_id: Optional[str] = None
        self.assignees = GitHubAssignee()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _obj(self, value: JsonValue) -> Dict[str, JsonValue]:
        """Read a JSON object.

        Args:
            value (JsonValue): The value.

        Returns:
            Dict[str, JsonValue]: The object, empty when the value is none.
        """
        return value if isinstance(value, dict) else {}

    def _arr(self, value: JsonValue) -> List[JsonValue]:
        """Read a JSON array.

        Args:
            value (JsonValue): The value.

        Returns:
            List[JsonValue]: The array, empty when the value is none.
        """
        return value if isinstance(value, list) else []

    def _text(self, value: JsonValue) -> str:
        """Read a JSON string.

        Args:
            value (JsonValue): The value.

        Returns:
            str: The string, empty when the value is none.
        """
        return value if isinstance(value, str) else ""

    def _nodes(self, value: JsonValue) -> List[Dict[str, JsonValue]]:
        """Read the ``nodes`` of a GraphQL connection.

        Args:
            value (JsonValue): The connection.

        Returns:
            List[Dict[str, JsonValue]]: The nodes that are objects.
        """
        return [node for node in self._arr(self._obj(value).get("nodes")) if isinstance(node, dict)]

    def _ids(self, values: List[str]) -> List[JsonValue]:
        """Turn strings into a JSON array.

        Args:
            values (List[str]): The strings.

        Returns:
            List[JsonValue]: The array.
        """
        return list(values)

    def _first_word(self, title: str) -> str:
        """Read the roadmap id of a title.

        Args:
            title (str): The title of an issue.

        Returns:
            str: Its first word, without a trailing colon.
        """
        words = title.split()
        self.logger.debug("Read the roadmap id of a title of %d words.", len(words))
        return words[0].rstrip(":") if words else ""

    def _coordinates(self, operation: str) -> Tuple[str, str]:
        """Read the owner and the name of the repository from the site.

        Args:
            operation (str): The operation that asks.

        Returns:
            Tuple[str, str]: The owner and the repository name.

        Raises:
            SEProjectToolRefusedError: When there is no site, or the site is not a repository address.
        """
        site = self.project.site if self.project is not None else None
        parts = urlparse(site).path.strip("/").split("/") if site else []
        if len(parts) < 2 or not parts[0] or not parts[1]:
            self.logger.error("The site holds no repository address.")
            raise self._error(
                SEProjectToolRefusedError,
                operation,
                "The setting project-management.site is not a repository address.",
                "Set project-management.site to https://<host>/<owner>/<repository> in harness.yaml.",
            )
        return parts[0], parts[1].removesuffix(".git")

    def _api(self, operation: str) -> GitHubApiClient:
        """Give the API client, building it from the site at first use.

        Args:
            operation (str): The operation that asks.

        Returns:
            GitHubApiClient: The client.
        """
        self._coordinates(operation)
        if self.client is None:
            site = self.project.site if self.project is not None else None
            parsed = urlparse(site or "")
            if parsed.hostname in self.HOSTS:
                self.client = GitHubApiClient("https://api.github.com/graphql", "https://api.github.com")
            else:
                root = f"{parsed.scheme}://{parsed.netloc}"
                self.client = GitHubApiClient(f"{root}/api/graphql", f"{root}/api/v3")
            self.logger.debug("Built the GitHub client for %s.", parsed.netloc)
        return self.client

    def _graphql(self, operation: str, name: str, variables: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Run one GraphQL document.

        Args:
            operation (str): The adapter operation.
            name (str): The name of the document.
            variables (Dict[str, JsonValue]): The variables.

        Returns:
            Dict[str, JsonValue]: The ``data`` object.
        """
        return self._api(operation).graphql(operation, name, variables)

    def _title(self, operation: str) -> str:
        """Give the title of the project.

        Args:
            operation (str): The operation that asks.

        Returns:
            str: The configured project name, else the name of the repository.
        """
        configured = self.project.project if self.project is not None else None
        self.logger.debug("The project is configured: %s.", bool(configured))
        return configured if configured else self._coordinates(operation)[1]

    def _kind_of(self, body: str) -> BoardItemKind:
        """Read the kind of an item from its body.

        Args:
            body (str): The body of the issue.

        Returns:
            BoardItemKind: The kind of the marker line, ``TICKET`` when there is none.
        """
        head, tail = self.KIND_MARKER.split("{kind}")
        for line in body.splitlines():
            text = line.strip()
            if text.startswith(head) and text.endswith(tail):
                value = text[len(head) : len(text) - len(tail)].strip()
                if value in {kind.value for kind in BoardItemKind}:
                    self.logger.debug("Read the kind %s from the body.", value)
                    return BoardItemKind(value)
        return BoardItemKind.TICKET

    def _blocked_of(self, body: str) -> List[str]:
        """Read the roadmap ids that block an item.

        Args:
            body (str): The body of the issue.

        Returns:
            List[str]: The roadmap ids of its blocked-by lines.
        """
        head = self.BLOCKED_LINE.split("{number}")[0]
        found: List[str] = []
        for line in body.splitlines():
            words = line.strip().split()
            if line.strip().startswith(head) and len(words) >= 4:
                found.append(words[3])
        self.logger.debug("Read %d blocked-by lines from the body.", len(found))
        return found

    def _account(self, user: Dict[str, JsonValue]) -> ToolAccount:
        """Build the account of a GitHub user.

        Args:
            user (Dict[str, JsonValue]): The user, with ``id``, ``login`` and ``name``.

        Returns:
            ToolAccount: The account, its display name the name else the login.
        """
        name = self._text(user.get("name")) or self._text(user.get("login"))
        self.logger.debug("Read the account %s.", self._text(user.get("id")))
        return ToolAccount(id=self._text(user.get("id")), display_name=name)

    def _state_of(self, status: Optional[str]) -> Optional[TicketState]:
        """Find the state of a Status value.

        Args:
            status (Optional[str]): The name of the column.

        Returns:
            Optional[TicketState]: The state, ``None`` with no mapping or no value.
        """
        return self.mapping.state_of(status) if self.mapping is not None and status else None

    def _placement(self, issue: Dict[str, JsonValue], project_id: str) -> Optional[Dict[str, JsonValue]]:
        """Find the entry of an issue on the project.

        Args:
            issue (Dict[str, JsonValue]): The issue, read with its ``projectItems``.
            project_id (str): The node id of the project.

        Returns:
            Optional[Dict[str, JsonValue]]: The project item, ``None`` when the issue is not on the project.
        """
        placed = self._nodes(issue.get("projectItems"))
        self.logger.debug("The issue sits on %d projects.", len(placed))
        return next((entry for entry in placed if self._obj(entry.get("project")).get("id") == project_id), None)

    def _status_of(self, entry: Optional[Dict[str, JsonValue]]) -> Optional[str]:
        """Read the Status value of a project item.

        Args:
            entry (Optional[Dict[str, JsonValue]]): The project item.

        Returns:
            Optional[str]: The name of the column, ``None`` when there is none.
        """
        return self._text(self._obj(self._obj(entry).get("fieldValueByName")).get("name")) or None if entry else None

    def _item_of(self, issue: Dict[str, JsonValue], state: Optional[TicketState]) -> BoardItem:
        """Read an issue as a board item.

        Args:
            issue (Dict[str, JsonValue]): The issue.
            state (Optional[TicketState]): The state of its column.

        Returns:
            BoardItem: The item.
        """
        title = self._text(issue.get("title"))
        body = self._text(issue.get("body"))
        parent = self._obj(issue.get("parent"))
        milestone = self._obj(issue.get("milestone"))
        item = BoardItem(
            roadmap_id=self._first_word(title),
            kind=self._kind_of(body),
            title=title,
            tool_id=self._text(issue.get("id")),
            url=self._text(issue.get("url")) or None,
            parent=self._first_word(self._text(parent.get("title"))) or None,
            blocked_by=self._blocked_of(body),
            column=state,
            closed=issue.get("closed") is True,
            assignee=self.assignees.holder(issue),
            milestone=self._text(milestone.get("title")) or None,
            labels=[self._text(label.get("name")) for label in self._nodes(issue.get("labels"))],
        )
        self.logger.debug("Read the issue %s as the item %s.", item.tool_id, item.roadmap_id)
        return item

    def _remember(self, node: Dict[str, JsonValue]) -> ProjectBoard:
        """Cache a project, its Status field and its options.

        Args:
            node (Dict[str, JsonValue]): The ``ProjectV2`` node.

        Returns:
            ProjectBoard: The project.
        """
        field = self._obj(node.get("field"))
        self.status_field = self._text(field.get("id")) or None
        self.options = {
            self._text(option.get("name")): self._text(option.get("id"))
            for option in self._arr(field.get("options"))
            if isinstance(option, dict)
        }
        self.board = ProjectBoard(
            tool_id=self._text(node.get("id")),
            name=self._text(node.get("title")),
            url=self._text(node.get("url")) or None,
        )
        self.logger.debug("Cached the project %s with %d columns.", self.board.name, len(self.options))
        return self.board

    def _repository(self, operation: str) -> Dict[str, JsonValue]:
        """Read the repository, with its labels, and cache its ids.

        Args:
            operation (str): The adapter operation.

        Returns:
            Dict[str, JsonValue]: The ``repository`` object.
        """
        owner, name = self._coordinates(operation)
        data = self._graphql(operation, "Repository", {"owner": owner, "name": name})
        repository = self._obj(data.get("repository"))
        self.repository_id = self._text(repository.get("id")) or None
        self.owner_id = self._text(self._obj(repository.get("owner")).get("id")) or None
        self.logger.debug("Read the repository %s/%s.", owner, name)
        return repository

    def _find_project(self, operation: str) -> Optional[ProjectBoard]:
        """Find the project by its exact title, without creating it.

        Args:
            operation (str): The adapter operation.

        Returns:
            Optional[ProjectBoard]: The project, ``None`` when the owner has none of that title.
        """
        if self.board is not None:
            return self.board
        title = self._title(operation)
        owner = self._coordinates(operation)[0]
        listed = self._paged(operation, "Projects", {"owner": owner, "title": title}, ("repositoryOwner", "projectsV2"))
        for node in listed:
            if node.get("title") == title:
                return self._remember(node)
        self.logger.debug("No project is titled %s.", title)
        return None

    def _project(self, operation: str) -> ProjectBoard:
        """Find the project, or create it.

        Args:
            operation (str): The adapter operation.

        Returns:
            ProjectBoard: The project.
        """
        found = self._find_project(operation)
        if found is not None:
            return found
        repository = self._repository(operation)
        variables: Dict[str, JsonValue] = {
            "ownerId": self.owner_id,
            "repositoryId": self._text(repository.get("id")),
            "title": self._title(operation),
        }
        data = self._graphql(operation, "CreateProject", variables)
        created = self._remember(self._obj(self._obj(data.get("createProjectV2")).get("projectV2")))
        self.logger.info("Created the project %s.", created.name)
        return created

    def _label_ids(self, operation: str, names: List[str]) -> List[str]:
        """Give the ids of labels, creating those the repository lacks.

        Args:
            operation (str): The adapter operation.
            names (List[str]): The label names.

        Returns:
            List[str]: The label ids, in the order of the names.
        """
        repository = self._repository(operation)
        owner, repository_name = self._coordinates(operation)
        every = self._paged(
            operation, "Repository", {"owner": owner, "name": repository_name}, ("repository", "labels")
        )
        known = {self._text(label.get("name")).lower(): self._text(label.get("id")) for label in every}
        for name in dict.fromkeys(names):
            if name.lower() not in known:
                variables: Dict[str, JsonValue] = {
                    "repositoryId": self._text(repository.get("id")),
                    "name": name,
                    "color": self.LABEL_COLOUR,
                }
                data = self._graphql(operation, "CreateLabel", variables)
                known[name.lower()] = self._text(self._obj(self._obj(data.get("createLabel")).get("label")).get("id"))
                self.logger.info("Created the label %s.", name)
        return [known[name.lower()] for name in dict.fromkeys(names)]

    def _milestones(self, operation: str) -> List[Dict[str, JsonValue]]:
        """List every page of the milestones of the repository.

        Args:
            operation (str): The adapter operation.

        Returns:
            List[Dict[str, JsonValue]]: The milestones, open and closed.
        """
        owner, name = self._coordinates(operation)
        found: List[Dict[str, JsonValue]] = []
        page = 1
        while True:
            path = f"/repos/{owner}/{name}/milestones?state=all&per_page={self.MILESTONE_PAGE}&page={page}"
            listed = [
                entry
                for entry in self._arr(self._api(operation).rest(operation, "GET", path))
                if isinstance(entry, dict)
            ]
            found.extend(listed)
            if len(listed) < self.MILESTONE_PAGE:
                self.logger.debug("Listed %d milestones of %s/%s.", len(found), owner, name)
                return found
            page += 1

    def _milestone_id(self, operation: str, name: str) -> str:
        """Give the node id of a milestone, creating it when it is missing.

        Args:
            operation (str): The adapter operation.
            name (str): The title of the milestone.

        Returns:
            str: The node id of the milestone.
        """
        for entry in self._milestones(operation):
            if entry.get("title") == name:
                self.logger.debug("The milestone %s exists.", name)
                return self._text(entry.get("node_id"))
        owner, repository = self._coordinates(operation)
        created = self._api(operation).rest(
            operation, "POST", f"/repos/{owner}/{repository}/milestones", {"title": name}
        )
        self.logger.info("Created the milestone %s.", name)
        return self._text(self._obj(created).get("node_id"))

    def _node(self, operation: str, tool_id: str) -> Dict[str, JsonValue]:
        """Read one issue with its project items.

        Args:
            operation (str): The adapter operation.
            tool_id (str): The node id of the issue.

        Returns:
            Dict[str, JsonValue]: The issue.

        Raises:
            SEProjectToolRefusedError: When there is no such issue.
        """
        data = self._graphql(operation, "Issue", {"id": tool_id})
        node = self._obj(data.get("node"))
        if not node.get("id"):
            self.logger.error("GitHub found no issue %s.", tool_id)
            raise self._error(
                SEProjectToolRefusedError,
                operation,
                "GitHub found no issue with that id.",
                "Check the id of the item.",
            )
        self.logger.debug("Read the issue %s.", tool_id)
        return node

    def _state_of_node(self, operation: str, node: Dict[str, JsonValue]) -> Optional[TicketState]:
        """Find the state of an issue on the project, without creating the project.

        Args:
            operation (str): The adapter operation.
            node (Dict[str, JsonValue]): The issue, read with its ``projectItems``.

        Returns:
            Optional[TicketState]: The state, ``None`` with no mapping, no project or no value.
        """
        if self.mapping is None:
            self.logger.debug("No mapping, so no state.")
            return None
        board = self._find_project(operation)
        if board is None:
            self.logger.debug("No project, so no state.")
            return None
        return self._state_of(self._status_of(self._placement(node, board.tool_id)))

    def _paged(
        self, operation: str, name: str, variables: Dict[str, JsonValue], path: Tuple[str, str]
    ) -> List[Dict[str, JsonValue]]:
        """Read every page of a GraphQL connection.

        Args:
            operation (str): The adapter operation.
            name (str): The name of the document.
            variables (Dict[str, JsonValue]): The variables, without ``after``.
            path (Tuple[str, str]): The keys that lead from ``data`` to the connection.

        Returns:
            List[Dict[str, JsonValue]]: The nodes of every page.
        """
        found: List[Dict[str, JsonValue]] = []
        cursor: Optional[str] = None
        while True:
            paged: Dict[str, JsonValue] = {**variables, "after": cursor}
            data = self._graphql(operation, name, paged)
            connection = self._obj(self._obj(data.get(path[0])).get(path[1]))
            found.extend(self._nodes(connection))
            info = self._obj(connection.get("pageInfo"))
            cursor = self._text(info.get("endCursor")) or None
            if info.get("hasNextPage") is not True or cursor is None:
                self.logger.debug("Read %d nodes of %s.", len(found), name)
                return found

    def _add_to_project(self, operation: str, board: ProjectBoard, issue_id: str) -> str:
        """Add an issue to the project.

        Args:
            operation (str): The adapter operation.
            board (ProjectBoard): The project.
            issue_id (str): The node id of the issue.

        Returns:
            str: The id of the project item.
        """
        data = self._graphql(operation, "AddProjectItem", {"projectId": board.tool_id, "contentId": issue_id})
        self.logger.info("Added the issue %s to the project %s.", issue_id, board.name)
        return self._text(self._obj(self._obj(data.get("addProjectV2ItemById")).get("item")).get("id"))

    def _rewrite(
        self, operation: str, node: Dict[str, JsonValue], title: str, body: str, label_ids: List[str]
    ) -> Dict[str, JsonValue]:
        """Send the new title, body and labels of an issue.

        Args:
            operation (str): The adapter operation.
            node (Dict[str, JsonValue]): The issue.
            title (str): The title.
            body (str): The body.
            label_ids (List[str]): The ids of its labels.

        Returns:
            Dict[str, JsonValue]: The updated issue.
        """
        variables: Dict[str, JsonValue] = {
            "id": self._text(node.get("id")),
            "title": title,
            "body": body,
            "labelIds": self._ids(label_ids),
        }
        data = self._graphql(operation, "UpdateIssue", variables)
        self.logger.info("Updated the issue %s.", self._text(node.get("id")))
        return self._obj(self._obj(data.get("updateIssue")).get("issue"))

    def _append_line(self, operation: str, node: Dict[str, JsonValue], line: str) -> None:
        """Write a line at the end of the body of an issue, once.

        Args:
            operation (str): The adapter operation.
            node (Dict[str, JsonValue]): The issue.
            line (str): The line.
        """
        body = self._text(node.get("body"))
        if line in body.splitlines():
            self.logger.debug("The body holds the line already.")
            return
        ids = [self._text(label.get("id")) for label in self._nodes(node.get("labels"))]
        self._rewrite(operation, node, self._text(node.get("title")), f"{body.rstrip()}\n\n{line}", ids)

    def _link_parent(self, from_id: str, to_id: str) -> ItemLink:
        """Make a sub-issue, or a task list line when GitHub refuses it.

        Args:
            from_id (str): The node id of the child.
            to_id (str): The node id of the parent.

        Returns:
            ItemLink: The link, exact for a sub-issue.
        """
        operation = "link"
        child = self._node(operation, from_id)
        if self._text(self._obj(child.get("parent")).get("id")) == to_id:
            self.logger.debug("The sub-issue exists already.")
            return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link="sub-issue", exact=True)
        try:
            self._graphql(operation, "AddSubIssue", {"issueId": to_id, "subIssueId": from_id})
        except SEProjectToolRefusedError:
            self.logger.warning("GitHub refused the sub-issue, so the parent gets a task list line.")
            line = self.TASK_LINE.format(
                number=child.get("number"), roadmap_id=self._first_word(self._text(child.get("title")))
            )
            self._append_line(operation, self._node(operation, to_id), line)
            return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link="task-list", exact=False)
        self.logger.info("Made %s a sub-issue of %s.", from_id, to_id)
        return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link="sub-issue", exact=True)

    def _link_blocked(self, from_id: str, to_id: str) -> ItemLink:
        """Write a blocked-by line in the body of the blocked item.

        Args:
            from_id (str): The node id of the blocked item.
            to_id (str): The node id of the prerequisite.

        Returns:
            ItemLink: The link, never exact.
        """
        operation = "link"
        blocker = self._node(operation, to_id)
        line = self.BLOCKED_LINE.format(
            number=blocker.get("number"), roadmap_id=self._first_word(self._text(blocker.get("title")))
        )
        self._append_line(operation, self._node(operation, from_id), line)
        self.logger.info("Wrote the blocked-by line of %s in %s.", to_id, from_id)
        return ItemLink(
            kind=LinkKind.BLOCKED_BY, from_id=from_id, to_id=to_id, tool_link="blocked-by-mention", exact=False
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the account and the scopes of the token.

        Returns:
            Union[AccessCheck, Degradation]: The account, the scopes granted and the scopes needed, or a degradation
                when GitHub gives no scopes for this token.
        """
        operation = "check_access"
        data = self._graphql(operation, "Viewer", {})
        needed = sorted({scope for scopes in self.TOKEN_SCOPES.values() for scope in scopes})
        granted = self._api(operation).granted_scopes
        if granted is None:
            return self._degrade(
                operation,
                "GitHub gives no scopes for this token",
                f"Give the token these scopes: {', '.join(needed)}.",
            )
        account = self._account(self._obj(data.get("viewer")))
        self.logger.info("Checked the access of %s.", account.display_name)
        return AccessCheck(account=account, granted=granted, needed=needed)

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the project of the repository's owner, or create it.

        Returns:
            Union[ProjectBoard, Degradation]: The project.
        """
        board = self._project("ensure_project")
        self.logger.debug("The project is %s.", board.name)
        return board

    def columns(self) -> Union[List[str], Degradation]:
        """List the options of the Status field.

        Returns:
            Union[List[str], Degradation]: The column names.
        """
        self._project("columns")
        self.logger.debug("The Status field has %d columns.", len(self.options))
        return list(self.options)

    def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column the Status field lacks.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing, in board order.
        """
        self._project("check_columns")
        missing = [state for state in ColumnMapping.STATES if mapping.column_for(state) not in self.options]
        self.logger.debug("%d columns are missing.", len(missing))
        return missing

    def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        """Create one issue on the project, unless one of that roadmap id exists.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap id.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            milestone (Optional[str]): The milestone, if any.

        Returns:
            Union[BoardItem, Degradation]: The item, the existing one when there is one.
        """
        operation = "create_item"
        board = self._project(operation)
        for item in self.list_items():
            if item.roadmap_id == roadmap_id:
                self.logger.debug("The project holds %s already.", roadmap_id)
                return item
        owner, name = self._coordinates(operation)
        for issue in self._paged(
            operation, "RepositoryIssues", {"owner": owner, "name": name}, ("repository", "issues")
        ):
            if self._first_word(self._text(issue.get("title"))) == roadmap_id:
                self._add_to_project(operation, board, self._text(issue.get("id")))
                self.logger.info("Added the issue of %s to the project.", roadmap_id)
                return self._item_of(issue, None)
        label_ids = self._label_ids(operation, labels)
        variables: Dict[str, JsonValue] = {
            "repositoryId": self.repository_id,
            "title": title if title.startswith(roadmap_id) else f"{roadmap_id} {title}",
            "body": f"{body}\n\n{self.KIND_MARKER.format(kind=kind.value)}",
            "labelIds": self._ids(label_ids),
            "milestoneId": self._milestone_id(operation, milestone) if milestone else None,
        }
        data = self._graphql(operation, "CreateIssue", variables)
        issue = self._obj(self._obj(data.get("createIssue")).get("issue"))
        self._add_to_project(operation, board, self._text(issue.get("id")))
        self.logger.info("Created the issue of %s.", roadmap_id)
        return self._item_of(issue, None)

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        """Update an issue, keeping its roadmap id, its kind, its added labels and its assignees.

        Args:
            tool_id (str): The node id of the issue.
            title (str): The title, without the roadmap id.
            body (str): The body.
            labels (List[str]): The labels to have.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        operation = "update_item"
        node = self._node(operation, tool_id)
        current = self._text(node.get("title"))
        roadmap_id = self._first_word(current)
        kind = self._kind_of(self._text(node.get("body")))
        held = {self._text(label.get("name")).lower() for label in self._nodes(node.get("labels"))}
        label_ids = [self._text(label.get("id")) for label in self._nodes(node.get("labels"))]
        extra = [label for label in labels if label.lower() not in held]
        if extra:
            label_ids.extend(self._label_ids(operation, extra))
        issue = self._rewrite(
            operation,
            node,
            title if title.startswith(roadmap_id) else f"{roadmap_id} {title}",
            f"{body}\n\n{self.KIND_MARKER.format(kind=kind.value)}",
            label_ids,
        )
        self.logger.info("Updated the item %s.", roadmap_id)
        return self._item_of(issue, self._state_of_node(operation, node))

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one issue as a board item.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        node = self._node("read_item", tool_id)
        self.logger.debug("Read the item %s.", tool_id)
        return self._item_of(node, self._state_of_node("read_item", node))

    def list_items(self) -> List[BoardItem]:
        """List the issues of the project, page by page.

        Returns:
            List[BoardItem]: The items.
        """
        operation = "list_items"
        board = self._project(operation)
        entries = self._paged(operation, "ProjectItems", {"projectId": board.tool_id}, ("node", "items"))
        items = [
            self._item_of(self._obj(entry.get("content")), self._state_of(self._status_of(entry)))
            for entry in entries
            if self._obj(entry.get("content")).get("id")
        ]
        self.logger.debug("Listed %d items.", len(items))
        return items

    def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two issues, by a sub-issue or by a line in a body.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The node id of the issue the link starts from.
            to_id (str): The node id of the issue the link points to.

        Returns:
            Union[ItemLink, Degradation]: The link, inexact when it is a line of a body.
        """
        match kind:
            case LinkKind.PARENT:
                return self._link_parent(from_id, to_id)
            case LinkKind.BLOCKED_BY:
                return self._link_blocked(from_id, to_id)

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Set the Status of an issue to the column of a state, in at most three requests.

        Args:
            tool_id (str): The node id of the issue.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The item, in the column of the state.

        Raises:
            SEProjectToolColumnError: When there is no mapping, or the column is not an option of the Status field.
        """
        operation = "move_item"
        if self.mapping is None:
            self.logger.error("No column is mapped for %s.", state.value)
            raise self._error(
                SEProjectToolColumnError,
                operation,
                f"No column is mapped for the state {state.value}.",
                "Map the columns in harness.yaml.",
            )
        column = self.mapping.column_for(state)
        board = self._project(operation)
        if column not in self.options:
            self.logger.error("The column %s is not an option of the Status field.", column)
            raise self._error(
                SEProjectToolColumnError,
                operation,
                f"The state {state.value} maps to the column {column}, which the Status field lacks.",
                "Add the column to the Status field, or change the mapping in harness.yaml.",
            )
        node = self._node(operation, tool_id)
        placed = self._placement(node, board.tool_id)
        item_id = self._text(placed.get("id")) if placed else self._add_to_project(operation, board, tool_id)
        variables: Dict[str, JsonValue] = {
            "projectId": board.tool_id,
            "itemId": item_id,
            "fieldId": self.status_field,
            "optionId": self.options[column],
        }
        self._graphql(operation, "SetStatus", variables)
        self.logger.info("Moved %s to the column %s.", tool_id, column)
        return self._item_of(node, state)

    def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close an issue, keeping its assignee.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        operation = "close_item"
        node = self._node(operation, tool_id)
        state = self._state_of_node(operation, node)
        if node.get("closed") is True:
            self.logger.debug("The issue %s is closed already.", tool_id)
            return self._item_of(node, state)
        data = self._graphql(operation, "CloseIssue", {"id": tool_id})
        self.logger.info("Closed the issue %s.", tool_id)
        return self._item_of(self._obj(self._obj(data.get("closeIssue")).get("issue")), state)

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create a milestone unless it exists.

        Args:
            name (str): The title of the milestone.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has milestones.
        """
        self._milestone_id("ensure_milestone", name)
        self.logger.debug("The milestone %s is ensured.", name)
        return None

    def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close a milestone unless it is closed already.

        Args:
            name (str): The title of the milestone.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has milestones.
        """
        operation = "close_milestone"
        owner, repository = self._coordinates(operation)
        for entry in self._milestones(operation):
            if entry.get("title") == name and entry.get("state") != "closed":
                path = f"/repos/{owner}/{repository}/milestones/{entry.get('number')}"
                self._api(operation).rest(operation, "PATCH", path, {"state": "closed"})
                self.logger.info("Closed the milestone %s.", name)
                return None
        self.logger.debug("The milestone %s is closed or missing.", name)
        return None

    def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the repository lacks.

        Args:
            labels (List[str]): The label names.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has labels.
        """
        if labels:
            self._label_ids("ensure_labels", labels)
        self.logger.debug("Ensured %d labels.", len(labels))
        return None

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign an issue to an account, unless another holds it.

        Args:
            tool_id (str): The node id of the issue.
            account (ToolAccount): The account to assign.

        Returns:
            Union[BoardItem, Degradation]: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: When another account holds the issue.
        """
        operation = "assign"
        node = self._node(operation, tool_id)
        state = self._state_of_node(operation, node)
        holder = self.assignees.holder(node)
        if self.assignees.check(operation, tool_id, holder, account):
            self.logger.debug("%s holds the issue already.", account.id)
            return self._item_of(node, state)
        data = self._graphql(operation, "AddAssignees", {"assignableId": tool_id, "assigneeIds": [account.id]})
        self.logger.info("Assigned the issue %s to %s.", tool_id, account.id)
        assigned = self._obj(self._obj(data.get("addAssigneesToAssignable")).get("assignable"))
        return self._item_of(assigned, state)

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignees of an issue.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has assignees.
        """
        operation = "unassign"
        holders = self._nodes(self._node(operation, tool_id).get("assignees"))
        if not holders:
            self.logger.debug("The issue %s has no assignee.", tool_id)
            return None
        ids = [self._text(holder.get("id")) for holder in holders]
        self._graphql(operation, "RemoveAssignees", {"assignableId": tool_id, "assigneeIds": self._ids(ids)})
        self.logger.info("Removed %d assignees of the issue %s.", len(ids), tool_id)
        return None

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the GitHub user of a login.

        Args:
            handle (str): The login.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when GitHub has no such user.
        """
        try:
            data = self._graphql("find_account", "User", {"login": handle})
        except SEProjectToolRefusedError:
            self.logger.warning("GitHub has no user %s.", handle)
            return None
        user = self._obj(data.get("user"))
        if not user.get("id"):
            return None
        account = self._account(user)
        self.logger.debug("Found the account %s.", account.id)
        return ToolAccount(id=account.id, display_name=account.display_name, handle=handle)

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove a label from an issue, when it has it.

        Args:
            tool_id (str): The node id of the issue.
            label (str): The label name.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has labels.
        """
        operation = "remove_label"
        for held in self._nodes(self._node(operation, tool_id).get("labels")):
            if held.get("name") == label:
                variables: Dict[str, JsonValue] = {"labelableId": tool_id, "labelIds": [self._text(held.get("id"))]}
                self._graphql(operation, "RemoveLabels", variables)
                self.logger.info("Removed the label %s from %s.", label, tool_id)
                return None
        self.logger.debug("The issue %s lacks the label %s.", tool_id, label)
        return None

    def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
        """Write one comment on one issue.

        Args:
            tool_id (str): The node id of the issue.
            body (str): The text of the comment.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has comments.

        Raises:
            SEProjectToolRefusedError: When there is no such issue, or GitHub refuses the comment.
            SEProjectToolError: When a call fails, as the subclass of its cause.
        """
        operation = "comment"
        number = self._node(operation, tool_id).get("number")
        owner, repository = self._coordinates(operation)
        path = f"/repos/{owner}/{repository}/issues/{number}/comments"
        self._api(operation).rest(operation, "POST", path, {"body": body})
        self.logger.info("Wrote a comment on the issue %s.", tool_id)
        return None

    def comments(self, tool_id: str) -> Union[List[str], Degradation]:
        """Read every comment of one issue.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Union[List[str], Degradation]: The bodies of the comments, oldest first, never a degradation.

        Raises:
            SEProjectToolRefusedError: When there is no such issue.
            SEProjectToolError: When a call fails, as the subclass of its cause.
        """
        operation = "comments"
        number = self._node(operation, tool_id).get("number")
        owner, repository = self._coordinates(operation)
        found: List[str] = []
        page = 1
        while True:
            path = f"/repos/{owner}/{repository}/issues/{number}/comments?per_page={self.COMMENTS_PAGE}&page={page}"
            listed = self._arr(self._api(operation).rest(operation, "GET", path))
            found.extend(self._text(self._obj(entry).get("body")) for entry in listed)
            self.logger.debug("Read page %d of the comments of %s, with %d entries.", page, tool_id, len(listed))
            if len(listed) < self.COMMENTS_PAGE:
                return found
            page += 1

    def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File an issue of the repository, once per fingerprint.

        Args:
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint that makes the filing idempotent.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one for a known fingerprint.
        """
        operation = "file_issue"
        marker = self.FINGERPRINT_MARKER.format(fingerprint=fingerprint)
        owner, name = self._coordinates(operation)
        for issue in self._paged(
            operation, "RepositoryIssues", {"owner": owner, "name": name}, ("repository", "issues")
        ):
            if marker in self._text(issue.get("body")).splitlines():
                self.logger.debug("The fingerprint %s is filed already.", fingerprint)
                return FiledIssue(
                    tool_id=self._text(issue.get("id")),
                    url=self._text(issue.get("url")) or None,
                    fingerprint=fingerprint,
                    kind=kind,
                )
        label_ids = self._label_ids(operation, labels)
        variables: Dict[str, JsonValue] = {
            "repositoryId": self.repository_id,
            "title": title,
            "body": f"{body}\n\n{marker}",
            "labelIds": self._ids(label_ids),
            "milestoneId": None,
        }
        data = self._graphql(operation, "CreateIssue", variables)
        issue = self._obj(self._obj(data.get("createIssue")).get("issue"))
        self.logger.info("Filed the issue %s.", self._text(issue.get("id")))
        return FiledIssue(
            tool_id=self._text(issue.get("id")),
            url=self._text(issue.get("url")) or None,
            fingerprint=fingerprint,
            kind=kind,
        )

    def board_url(self) -> Optional[str]:
        """Give the address of the project.

        Returns:
            Optional[str]: The address of the project.
        """
        return self._project("board_url").url
