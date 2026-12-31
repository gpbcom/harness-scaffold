from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, ClassVar, Dict, FrozenSet, List, Optional, Tuple, Type, TypeVar, Union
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
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.addition.addition import AddAssigneesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.removal.removal import RemoveAssigneesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.closure.closure import CloseIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.creation.creation import CreateIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.subissue.subissue import AddSubIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.update.update import UpdateIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.creation.creation import CreateLabelAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.removal.removal import RemoveLabelsAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.creation.creation import CreateProjectAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.item.item import AddProjectItemAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.status.status import SetStatusAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.issue.issue import IssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.item.item import ProjectItemsAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.project import ProjectsAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.backlog.backlog import RepositoryIssuesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.repository import RepositoryAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.user.user import UserAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.viewer.viewer import ViewerAnswer
from hscaffold.model.extension.adapter.pm.github.comment.comment import CommentResource
from hscaffold.model.extension.adapter.pm.github.milestone.enums import MilestoneState
from hscaffold.model.extension.adapter.pm.github.milestone.milestone import MilestoneResource
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from hscaffold.model.extension.adapter.pm.github.node.issue.placement.placement import PlacementNode
from hscaffold.model.extension.adapter.pm.github.node.page.page import NodePage
from hscaffold.model.extension.adapter.pm.github.node.project.item.item import ProjectItemNode
from hscaffold.model.extension.adapter.pm.github.node.project.project import ProjectNode
from hscaffold.model.extension.adapter.pm.github.node.repository.repository import RepositoryNode
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount

AnswerT = TypeVar("AnswerT", bound=GitHubAnswer)
NodeT = TypeVar("NodeT", bound=GitHubGraphqlModel)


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

    def _account(self, user: UserNode) -> ToolAccount:
        """Build the account of a GitHub user.

        Args:
            user (UserNode): The user.

        Returns:
            ToolAccount: The account, its display name the name else the login.
        """
        self.logger.debug("Read the account %s.", user.id)
        return ToolAccount(id=user.id, display_name=user.name or user.login)

    def _holder(self, issue: IssueNode) -> Optional[ToolAccount]:
        """Read the account that holds an issue.

        Args:
            issue (IssueNode): The issue.

        Returns:
            Optional[ToolAccount]: The account of its first assignee, ``None`` when it has none.
        """
        if not issue.assignees.nodes:
            self.logger.debug("The issue has no assignee.")
            return None
        return self._account(issue.assignees.nodes[0])

    def _state_of(self, status: Optional[str]) -> Optional[TicketState]:
        """Find the state of a Status value.

        Args:
            status (Optional[str]): The name of the column.

        Returns:
            Optional[TicketState]: The state, ``None`` with no mapping or no value.
        """
        return self.mapping.state_of(status) if self.mapping is not None and status else None

    def _placement(self, issue: IssueNode, project_id: str) -> Optional[PlacementNode]:
        """Find the entry of an issue on the project.

        Args:
            issue (IssueNode): The issue, read with its project items.
            project_id (str): The node id of the project.

        Returns:
            Optional[PlacementNode]: The project item, ``None`` when the issue is not on the project.
        """
        placed = issue.project_items.nodes if issue.project_items is not None else []
        self.logger.debug("The issue sits on %d projects.", len(placed))
        return next((entry for entry in placed if entry.project.id == project_id), None)

    def _status_of(self, entry: Optional[Union[PlacementNode, ProjectItemNode]]) -> Optional[str]:
        """Read the Status value of a project item.

        Args:
            entry (Optional[Union[PlacementNode, ProjectItemNode]]): The project item.

        Returns:
            Optional[str]: The name of the column, ``None`` when there is none.
        """
        if entry is None or entry.field_value_by_name is None:
            self.logger.debug("The item has no Status value.")
            return None
        return entry.field_value_by_name.name or None

    def _item_of(self, issue: IssueNode, state: Optional[TicketState]) -> BoardItem:
        """Read an issue as a board item.

        Args:
            issue (IssueNode): The issue.
            state (Optional[TicketState]): The state of its column.

        Returns:
            BoardItem: The item.
        """
        item = BoardItem(
            roadmap_id=self._first_word(issue.title),
            kind=self._kind_of(issue.body),
            title=issue.title,
            tool_id=issue.id,
            url=issue.url or None,
            parent=(self._first_word(issue.parent.title) or None) if issue.parent else None,
            blocked_by=self._blocked_of(issue.body),
            column=state,
            closed=issue.closed,
            assignee=self._holder(issue),
            milestone=(issue.milestone.title or None) if issue.milestone else None,
            labels=[label.name for label in issue.labels.nodes],
        )
        self.logger.debug("Read the issue %s as the item %s.", item.tool_id, item.roadmap_id)
        return item

    def _remember(self, node: ProjectNode) -> ProjectBoard:
        """Cache a project, its Status field and its options.

        Args:
            node (ProjectNode): The project node.

        Returns:
            ProjectBoard: The project.
        """
        self.status_field = node.field.id if node.field else None
        self.options = {option.name: option.id for option in node.field.options} if node.field else {}
        self.board = ProjectBoard(tool_id=node.id, name=node.title, url=node.url or None)
        self.logger.debug("Cached the project %s with %d columns.", self.board.name, len(self.options))
        return self.board

    async def _graphql(self, operation: str, answer: Type[AnswerT], variables: Dict[str, JsonValue]) -> AnswerT:
        """Run the GraphQL document of an answer model.

        Args:
            operation (str): The adapter operation.
            answer (Type[AnswerT]): The model of the answer.
            variables (Dict[str, JsonValue]): The variables.

        Returns:
            AnswerT: The answer.
        """
        return await self._api(operation).graphql(operation, answer, variables)

    async def _repository(self, operation: str) -> RepositoryNode:
        """Read the repository, with its labels, and cache its ids.

        Args:
            operation (str): The adapter operation.

        Returns:
            RepositoryNode: The repository.
        """
        owner, name = self._coordinates(operation)
        repository = (await self._graphql(operation, RepositoryAnswer, {"owner": owner, "name": name})).repository
        self.repository_id = repository.id
        self.owner_id = repository.owner.id
        self.logger.debug("Read the repository %s/%s.", owner, name)
        return repository

    async def _find_project(self, operation: str) -> Optional[ProjectBoard]:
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
        listed = await self._paged(
            operation,
            ProjectsAnswer,
            {"owner": owner, "title": title},
            lambda found: found.repository_owner.projects_v2 if found.repository_owner else None,
        )
        for node in listed:
            if node.title == title:
                return self._remember(node)
        self.logger.debug("No project is titled %s.", title)
        return None

    async def _project(self, operation: str) -> ProjectBoard:
        """Find the project, or create it.

        Args:
            operation (str): The adapter operation.

        Returns:
            ProjectBoard: The project.
        """
        found = await self._find_project(operation)
        if found is not None:
            return found
        repository = await self._repository(operation)
        variables: Dict[str, JsonValue] = {
            "ownerId": self.owner_id,
            "repositoryId": repository.id,
            "title": self._title(operation),
        }
        answer = await self._graphql(operation, CreateProjectAnswer, variables)
        created = self._remember(answer.create_project_v2.project_v2)
        self.logger.info("Created the project %s.", created.name)
        return created

    async def _label_ids(self, operation: str, names: List[str]) -> List[str]:
        """Give the ids of labels, creating those the repository lacks.

        Args:
            operation (str): The adapter operation.
            names (List[str]): The label names.

        Returns:
            List[str]: The label ids, in the order of the names.
        """
        repository = await self._repository(operation)
        owner, repository_name = self._coordinates(operation)
        every = await self._paged(
            operation,
            RepositoryAnswer,
            {"owner": owner, "name": repository_name},
            lambda found: found.repository.labels,
        )
        known = {label.name.lower(): label.id for label in every}
        for name in dict.fromkeys(names):
            if name.lower() not in known:
                variables: Dict[str, JsonValue] = {
                    "repositoryId": repository.id,
                    "name": name,
                    "color": self.LABEL_COLOUR,
                }
                known[name.lower()] = (
                    await self._graphql(operation, CreateLabelAnswer, variables)
                ).create_label.label.id
                self.logger.info("Created the label %s.", name)
        return [known[name.lower()] for name in dict.fromkeys(names)]

    async def _milestones(self, operation: str) -> List[MilestoneResource]:
        """List every page of the milestones of the repository.

        Args:
            operation (str): The adapter operation.

        Returns:
            List[MilestoneResource]: The milestones, open and closed.
        """
        owner, name = self._coordinates(operation)
        found: List[MilestoneResource] = []
        page = 1
        while True:
            path = f"/repos/{owner}/{name}/milestones?state=all&per_page={self.MILESTONE_PAGE}&page={page}"
            listed = await self._api(operation).rest_list(operation, path, MilestoneResource)
            found.extend(listed)
            if len(listed) < self.MILESTONE_PAGE:
                self.logger.debug("Listed %d milestones of %s/%s.", len(found), owner, name)
                return found
            page += 1

    async def _milestone_id(self, operation: str, name: str) -> str:
        """Give the node id of a milestone, creating it when it is missing.

        Args:
            operation (str): The adapter operation.
            name (str): The title of the milestone.

        Returns:
            str: The node id of the milestone.
        """
        for entry in await self._milestones(operation):
            if entry.title == name:
                self.logger.debug("The milestone %s exists.", name)
                return entry.node_id
        owner, repository = self._coordinates(operation)
        created = await self._api(operation).rest(
            operation, "POST", f"/repos/{owner}/{repository}/milestones", MilestoneResource, {"title": name}
        )
        self.logger.info("Created the milestone %s.", name)
        return created.node_id

    async def _node(self, operation: str, tool_id: str) -> IssueNode:
        """Read one issue with its project items.

        Args:
            operation (str): The adapter operation.
            tool_id (str): The node id of the issue.

        Returns:
            IssueNode: The issue.

        Raises:
            SEProjectToolRefusedError: When there is no such issue.
        """
        node = (await self._graphql(operation, IssueAnswer, {"id": tool_id})).node
        if node is None:
            self.logger.error("GitHub found no issue %s.", tool_id)
            raise self._error(
                SEProjectToolRefusedError,
                operation,
                "GitHub found no issue with that id.",
                "Check the id of the item.",
            )
        self.logger.debug("Read the issue %s.", tool_id)
        return node

    async def _state_of_node(self, operation: str, node: IssueNode) -> Optional[TicketState]:
        """Find the state of an issue on the project, without creating the project.

        Args:
            operation (str): The adapter operation.
            node (IssueNode): The issue, read with its project items.

        Returns:
            Optional[TicketState]: The state, ``None`` with no mapping, no project or no value.
        """
        if self.mapping is None:
            self.logger.debug("No mapping, so no state.")
            return None
        board = await self._find_project(operation)
        if board is None:
            self.logger.debug("No project, so no state.")
            return None
        return self._state_of(self._status_of(self._placement(node, board.tool_id)))

    async def _paged(
        self,
        operation: str,
        answer: Type[AnswerT],
        variables: Dict[str, JsonValue],
        page_of: Callable[[AnswerT], Optional[NodePage[NodeT]]],
    ) -> List[NodeT]:
        """Read every page of a GraphQL connection.

        Args:
            operation (str): The adapter operation.
            answer (Type[AnswerT]): The model of the answer of each page.
            variables (Dict[str, JsonValue]): The variables, without ``after``.
            page_of (Callable[[AnswerT], Optional[NodePage[NodeT]]]): Reads the page of an answer, ``None`` when the
                answer holds none.

        Returns:
            List[NodeT]: The nodes of every page.
        """
        found: List[NodeT] = []
        cursor: Optional[str] = None
        while True:
            paged: Dict[str, JsonValue] = {**variables, "after": cursor}
            page = page_of(await self._graphql(operation, answer, paged))
            cursor = None
            if page is not None:
                found.extend(page.nodes)
                cursor = page.page_info.end_cursor if page.page_info.has_next_page else None
            if cursor is None:
                self.logger.debug("Read %d nodes of %s.", len(found), answer.DOCUMENT)
                return found

    async def _add_to_project(self, operation: str, board: ProjectBoard, issue_id: str) -> str:
        """Add an issue to the project.

        Args:
            operation (str): The adapter operation.
            board (ProjectBoard): The project.
            issue_id (str): The node id of the issue.

        Returns:
            str: The id of the project item.
        """
        variables: Dict[str, JsonValue] = {"projectId": board.tool_id, "contentId": issue_id}
        answer = await self._graphql(operation, AddProjectItemAnswer, variables)
        self.logger.info("Added the issue %s to the project %s.", issue_id, board.name)
        return answer.add_project_v2_item_by_id.item.id

    async def _rewrite(self, operation: str, node: IssueNode, title: str, body: str, label_ids: List[str]) -> IssueNode:
        """Send the new title, body and labels of an issue.

        Args:
            operation (str): The adapter operation.
            node (IssueNode): The issue.
            title (str): The title.
            body (str): The body.
            label_ids (List[str]): The ids of its labels.

        Returns:
            IssueNode: The updated issue.
        """
        variables: Dict[str, JsonValue] = {
            "id": node.id,
            "title": title,
            "body": body,
            "labelIds": self._ids(label_ids),
        }
        answer = await self._graphql(operation, UpdateIssueAnswer, variables)
        self.logger.info("Updated the issue %s.", node.id)
        return answer.update_issue.issue

    async def _append_line(self, operation: str, node: IssueNode, line: str) -> None:
        """Write a line at the end of the body of an issue, once.

        Args:
            operation (str): The adapter operation.
            node (IssueNode): The issue.
            line (str): The line.
        """
        if line in node.body.splitlines():
            self.logger.debug("The body holds the line already.")
            return
        ids = [label.id for label in node.labels.nodes]
        await self._rewrite(operation, node, node.title, f"{node.body.rstrip()}\n\n{line}", ids)

    async def _link_parent(self, from_id: str, to_id: str) -> ItemLink:
        """Make a sub-issue, or a task list line when GitHub refuses it.

        Args:
            from_id (str): The node id of the child.
            to_id (str): The node id of the parent.

        Returns:
            ItemLink: The link, exact for a sub-issue.
        """
        operation = "link"
        child = await self._node(operation, from_id)
        if child.parent is not None and child.parent.id == to_id:
            self.logger.debug("The sub-issue exists already.")
            return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link="sub-issue", exact=True)
        try:
            await self._graphql(operation, AddSubIssueAnswer, {"issueId": to_id, "subIssueId": from_id})
        except SEProjectToolRefusedError:
            self.logger.warning("GitHub refused the sub-issue, so the parent gets a task list line.")
            line = self.TASK_LINE.format(number=child.number, roadmap_id=self._first_word(child.title))
            await self._append_line(operation, await self._node(operation, to_id), line)
            return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link="task-list", exact=False)
        self.logger.info("Made %s a sub-issue of %s.", from_id, to_id)
        return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link="sub-issue", exact=True)

    async def _link_blocked(self, from_id: str, to_id: str) -> ItemLink:
        """Write a blocked-by line in the body of the blocked item.

        Args:
            from_id (str): The node id of the blocked item.
            to_id (str): The node id of the prerequisite.

        Returns:
            ItemLink: The link, never exact.
        """
        operation = "link"
        blocker = await self._node(operation, to_id)
        line = self.BLOCKED_LINE.format(number=blocker.number, roadmap_id=self._first_word(blocker.title))
        await self._append_line(operation, await self._node(operation, from_id), line)
        self.logger.info("Wrote the blocked-by line of %s in %s.", to_id, from_id)
        return ItemLink(
            kind=LinkKind.BLOCKED_BY, from_id=from_id, to_id=to_id, tool_link="blocked-by-mention", exact=False
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Give the address of the project that ``ensure_project`` holds, sending nothing.

        Returns:
            Optional[str]: The address of the project, ``None`` when no project has been read.
        """
        return self.board.url if self.board is not None else None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the account and the scopes of the token.

        Returns:
            Union[AccessCheck, Degradation]: The account, the scopes granted and the scopes needed, or a degradation
                when GitHub gives no scopes for this token.
        """
        operation = "check_access"
        viewer = (await self._graphql(operation, ViewerAnswer, {})).viewer
        needed = sorted({scope for scopes in self.TOKEN_SCOPES.values() for scope in scopes})
        granted = self._api(operation).granted_scopes
        if granted is None:
            return self._degrade(
                operation,
                "GitHub gives no scopes for this token",
                f"Give the token these scopes: {', '.join(needed)}.",
            )
        account = self._account(viewer)
        self.logger.info("Checked the access of %s.", account.display_name)
        return AccessCheck(account=account, granted=granted, needed=needed)

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the project of the repository's owner, or create it.

        Returns:
            Union[ProjectBoard, Degradation]: The project.
        """
        board = await self._project("ensure_project")
        self.logger.debug("The project is %s.", board.name)
        return board

    async def columns(self) -> Union[List[str], Degradation]:
        """List the options of the Status field.

        Returns:
            Union[List[str], Degradation]: The column names.
        """
        await self._project("columns")
        self.logger.debug("The Status field has %d columns.", len(self.options))
        return list(self.options)

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column the Status field lacks.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing, in board order.
        """
        await self._project("check_columns")
        missing = [state for state in ColumnMapping.STATES if mapping.column_for(state) not in self.options]
        self.logger.debug("%d columns are missing.", len(missing))
        return missing

    async def create_item(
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
        board = await self._project(operation)
        for item in await self.list_items():
            if item.roadmap_id == roadmap_id:
                self.logger.debug("The project holds %s already.", roadmap_id)
                return item
        owner, name = self._coordinates(operation)
        for issue in await self._paged(
            operation, RepositoryIssuesAnswer, {"owner": owner, "name": name}, lambda found: found.repository.issues
        ):
            if self._first_word(issue.title) == roadmap_id:
                await self._add_to_project(operation, board, issue.id)
                self.logger.info("Added the issue of %s to the project.", roadmap_id)
                return self._item_of(issue, None)
        label_ids = await self._label_ids(operation, labels)
        variables: Dict[str, JsonValue] = {
            "repositoryId": self.repository_id,
            "title": title if title.startswith(roadmap_id) else f"{roadmap_id} {title}",
            "body": f"{body}\n\n{self.KIND_MARKER.format(kind=kind.value)}",
            "labelIds": self._ids(label_ids),
            "milestoneId": await self._milestone_id(operation, milestone) if milestone else None,
        }
        issue = (await self._graphql(operation, CreateIssueAnswer, variables)).create_issue.issue
        await self._add_to_project(operation, board, issue.id)
        self.logger.info("Created the issue of %s.", roadmap_id)
        return self._item_of(issue, None)

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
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
        node = await self._node(operation, tool_id)
        roadmap_id = self._first_word(node.title)
        kind = self._kind_of(node.body)
        held = {label.name.lower() for label in node.labels.nodes}
        label_ids = [label.id for label in node.labels.nodes]
        extra = [label for label in labels if label.lower() not in held]
        if extra:
            label_ids.extend(await self._label_ids(operation, extra))
        issue = await self._rewrite(
            operation,
            node,
            title if title.startswith(roadmap_id) else f"{roadmap_id} {title}",
            f"{body}\n\n{self.KIND_MARKER.format(kind=kind.value)}",
            label_ids,
        )
        self.logger.info("Updated the item %s.", roadmap_id)
        return self._item_of(issue, await self._state_of_node(operation, node))

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one issue as a board item.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        node = await self._node("read_item", tool_id)
        self.logger.debug("Read the item %s.", tool_id)
        return self._item_of(node, await self._state_of_node("read_item", node))

    async def list_items(self) -> List[BoardItem]:
        """List the issues of the project, page by page.

        Returns:
            List[BoardItem]: The items.
        """
        operation = "list_items"
        board = await self._project(operation)
        entries = await self._paged(
            operation,
            ProjectItemsAnswer,
            {"projectId": board.tool_id},
            lambda found: found.node.items if found.node else None,
        )
        items = [
            self._item_of(entry.content, self._state_of(self._status_of(entry)))
            for entry in entries
            if entry.content is not None
        ]
        self.logger.debug("Listed %d items.", len(items))
        return items

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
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
                return await self._link_parent(from_id, to_id)
            case LinkKind.BLOCKED_BY:
                return await self._link_blocked(from_id, to_id)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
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
        board = await self._project(operation)
        if column not in self.options:
            self.logger.error("The column %s is not an option of the Status field.", column)
            raise self._error(
                SEProjectToolColumnError,
                operation,
                f"The state {state.value} maps to the column {column}, which the Status field lacks.",
                "Add the column to the Status field, or change the mapping in harness.yaml.",
            )
        node = await self._node(operation, tool_id)
        placed = self._placement(node, board.tool_id)
        item_id = placed.id if placed else await self._add_to_project(operation, board, tool_id)
        variables: Dict[str, JsonValue] = {
            "projectId": board.tool_id,
            "itemId": item_id,
            "fieldId": self.status_field,
            "optionId": self.options[column],
        }
        await self._graphql(operation, SetStatusAnswer, variables)
        self.logger.info("Moved %s to the column %s.", tool_id, column)
        return self._item_of(node, state)

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close an issue, keeping its assignee.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        operation = "close_item"
        node = await self._node(operation, tool_id)
        state = await self._state_of_node(operation, node)
        if node.closed:
            self.logger.debug("The issue %s is closed already.", tool_id)
            return self._item_of(node, state)
        closed = (await self._graphql(operation, CloseIssueAnswer, {"id": tool_id})).close_issue.issue
        self.logger.info("Closed the issue %s.", tool_id)
        return self._item_of(closed, state)

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create a milestone unless it exists.

        Args:
            name (str): The title of the milestone.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has milestones.
        """
        await self._milestone_id("ensure_milestone", name)
        self.logger.debug("The milestone %s is ensured.", name)
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close a milestone unless it is closed already.

        Args:
            name (str): The title of the milestone.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has milestones.
        """
        operation = "close_milestone"
        owner, repository = self._coordinates(operation)
        for entry in await self._milestones(operation):
            if entry.title == name and entry.state != MilestoneState.CLOSED:
                path = f"/repos/{owner}/{repository}/milestones/{entry.number}"
                body: Dict[str, JsonValue] = {"state": MilestoneState.CLOSED.value}
                await self._api(operation).rest(operation, "PATCH", path, MilestoneResource, body)
                self.logger.info("Closed the milestone %s.", name)
                return None
        self.logger.debug("The milestone %s is closed or missing.", name)
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the repository lacks.

        Args:
            labels (List[str]): The label names.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has labels.
        """
        if labels:
            await self._label_ids("ensure_labels", labels)
        self.logger.debug("Ensured %d labels.", len(labels))
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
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
        node = await self._node(operation, tool_id)
        state = await self._state_of_node(operation, node)
        holder = self._holder(node)
        if self.assignees.check(operation, tool_id, holder, account):
            self.logger.debug("%s holds the issue already.", account.id)
            return self._item_of(node, state)
        variables: Dict[str, JsonValue] = {"assignableId": tool_id, "assigneeIds": [account.id]}
        answer = await self._graphql(operation, AddAssigneesAnswer, variables)
        self.logger.info("Assigned the issue %s to %s.", tool_id, account.id)
        return self._item_of(answer.add_assignees_to_assignable.assignable, state)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignees of an issue.

        Args:
            tool_id (str): The node id of the issue.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has assignees.
        """
        operation = "unassign"
        holders = (await self._node(operation, tool_id)).assignees.nodes
        if not holders:
            self.logger.debug("The issue %s has no assignee.", tool_id)
            return None
        ids = [holder.id for holder in holders]
        variables: Dict[str, JsonValue] = {"assignableId": tool_id, "assigneeIds": self._ids(ids)}
        await self._graphql(operation, RemoveAssigneesAnswer, variables)
        self.logger.info("Removed %d assignees of the issue %s.", len(ids), tool_id)
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the GitHub user of a login.

        Args:
            handle (str): The login.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when GitHub has no such user.
        """
        try:
            user = (await self._graphql("find_account", UserAnswer, {"login": handle})).user
        except SEProjectToolRefusedError:
            self.logger.warning("GitHub has no user %s.", handle)
            return None
        if user is None:
            return None
        account = self._account(user)
        self.logger.debug("Found the account %s.", account.id)
        return ToolAccount(id=account.id, display_name=account.display_name, handle=handle)

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove a label from an issue, when it has it.

        Args:
            tool_id (str): The node id of the issue.
            label (str): The label name.

        Returns:
            Optional[Degradation]: Always ``None``, as GitHub has labels.
        """
        operation = "remove_label"
        for held in (await self._node(operation, tool_id)).labels.nodes:
            if held.name == label:
                variables: Dict[str, JsonValue] = {"labelableId": tool_id, "labelIds": [held.id]}
                await self._graphql(operation, RemoveLabelsAnswer, variables)
                self.logger.info("Removed the label %s from %s.", label, tool_id)
                return None
        self.logger.debug("The issue %s lacks the label %s.", tool_id, label)
        return None

    async def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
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
        number = (await self._node(operation, tool_id)).number
        owner, repository = self._coordinates(operation)
        path = f"/repos/{owner}/{repository}/issues/{number}/comments"
        await self._api(operation).rest(operation, "POST", path, CommentResource, {"body": body})
        self.logger.info("Wrote a comment on the issue %s.", tool_id)
        return None

    async def comments(self, tool_id: str) -> Union[List[str], Degradation]:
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
        number = (await self._node(operation, tool_id)).number
        owner, repository = self._coordinates(operation)
        found: List[str] = []
        page = 1
        while True:
            path = f"/repos/{owner}/{repository}/issues/{number}/comments?per_page={self.COMMENTS_PAGE}&page={page}"
            listed = await self._api(operation).rest_list(operation, path, CommentResource)
            found.extend(entry.body for entry in listed)
            self.logger.debug("Read page %d of the comments of %s, with %d entries.", page, tool_id, len(listed))
            if len(listed) < self.COMMENTS_PAGE:
                return found
            page += 1

    async def file_issue(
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
        for issue in await self._paged(
            operation, RepositoryIssuesAnswer, {"owner": owner, "name": name}, lambda found: found.repository.issues
        ):
            if marker in issue.body.splitlines():
                self.logger.debug("The fingerprint %s is filed already.", fingerprint)
                return FiledIssue(
                    tool_id=issue.id,
                    url=issue.url or None,
                    fingerprint=fingerprint,
                    kind=kind,
                )
        label_ids = await self._label_ids(operation, labels)
        variables: Dict[str, JsonValue] = {
            "repositoryId": self.repository_id,
            "title": title,
            "body": f"{body}\n\n{marker}",
            "labelIds": self._ids(label_ids),
            "milestoneId": None,
        }
        issue = (await self._graphql(operation, CreateIssueAnswer, variables)).create_issue.issue
        self.logger.info("Filed the issue %s.", issue.id)
        return FiledIssue(
            tool_id=issue.id,
            url=issue.url or None,
            fingerprint=fingerprint,
            kind=kind,
        )
