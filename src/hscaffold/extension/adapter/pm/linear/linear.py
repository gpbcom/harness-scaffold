from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Type, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.linear.reader.reader import LinearIssueReader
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
    SEProjectToolTransitionError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.linear.account.user.user import LinearUser
from hscaffold.model.extension.adapter.pm.linear.answer.issue.create.create import LinearIssueCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.issue import LinearIssueAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.label.label import LinearIssueLabelCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.page.page import LinearIssuesAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.relation.relation import LinearIssueRelationCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.update.update import LinearIssueUpdateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.create.create import LinearProjectCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.project import LinearProjectsAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.update.update import LinearProjectUpdateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.team.label.label import LinearTeamLabelsAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.team.team import LinearTeamAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.user.user import LinearUsersAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.viewer.viewer import LinearViewerAnswer
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.info import LinearPageInfo
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel
from hscaffold.model.extension.adapter.pm.linear.payload.issue.issue import LinearIssuePayload
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject
from hscaffold.model.extension.adapter.pm.linear.state.state import LinearState
from hscaffold.model.extension.adapter.pm.linear.team.team import LinearTeam
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class LinearAdapter(ProjectToolAdapter):
    """The project-management interface of I-T04-01 on Linear (REQ-T04-08).

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``linear``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What Linear does natively.
        NEEDED_PERMISSIONS (ClassVar[Tuple[str, ...]]): The permissions the token needs.
        FINGERPRINT_MARKER (ClassVar[str]): The line that carries the fingerprint of a filed issue.
        PARENT_LINK (ClassVar[str]): The tool's name of a parent link.
        BLOCKS_LINK (ClassVar[str]): The tool's name of a blocking relation.
        SELF_LINK (ClassVar[str]): The tool's name of a link of an item to itself, which is none.
        BOARD_URL (ClassVar[str]): The address of the board of a team.
        project (Optional[ProjectManagementConfig]): The project-management section of the configuration.
        mapping (Optional[ColumnMapping]): The columns of the ticket states.
        client (LinearGraphqlClient): The GraphQL client.
        reader (LinearIssueReader): Reads the issues as board items.
        team (Optional[LinearTeam]): The team of the project, looked up once.
        url_key (str): The URL key of the organisation, known with the team.
        labels (Dict[str, str]): The ids of the team's labels by name, known with the team.
        logger (Logger): Logger of the adapter.

    Notes:
        - It makes no call and reads no credential when built.
        - **The assignee is never sent by an update, a move or a close.**
        - The token stays in the client: it is in no return value, log line or error.
    """

    ID: ClassVar[str] = "linear"
    DISPLAY_NAME: ClassVar[str] = "Linear"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {PmCapability.ASSIGNEES, PmCapability.BLOCKED_BY_LINKS, PmCapability.LABELS, PmCapability.PARENT_LINKS}
    )
    NEEDED_PERMISSIONS: ClassVar[Tuple[str, ...]] = ("read", "write")
    FINGERPRINT_MARKER: ClassVar[str] = "hscaffold-fingerprint: {fingerprint}"
    PARENT_LINK: ClassVar[str] = "parent"
    BLOCKS_LINK: ClassVar[str] = "blocks"
    SELF_LINK: ClassVar[str] = "none"
    BOARD_URL: ClassVar[str] = "https://linear.app/{url_key}/team/{key}"

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        client: Optional[LinearGraphqlClient] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter, with no call and no credential read.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            client (Optional[LinearGraphqlClient]): The GraphQL client, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.client = client if client is not None else LinearGraphqlClient()
        self.reader = LinearIssueReader(mapping)
        self.team: Optional[LinearTeam] = None
        self.url_key = ""
        self.labels: Dict[str, str] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(
        self, error_class: Type[SEProjectToolError], operation: str, cause: str, action: str
    ) -> SEProjectToolError:
        """Log and build one project tool error, for ``raise self._unsupported(...)``.

        Args:
            error_class (Type[SEProjectToolError]): The class of the error.
            operation (str): The operation that failed.
            cause (str): Why it failed.
            action (str): What the person can do.

        Returns:
            SEProjectToolError: The error to raise.
        """
        return self._error(error_class, operation, cause, action)

    def _configured_key(self) -> str:
        """Return the key of the team the configuration names.

        Returns:
            str: The key, empty when none is set.
        """
        if self.project is None or not self.project.project:
            self.logger.debug("No team key is set.")
            return ""
        return self.project.project

    def _address(self, team: LinearTeam) -> str:
        """Return the address of the board of a team.

        Args:
            team (LinearTeam): The team, looked up with the URL key of its organisation.

        Returns:
            str: The address.
        """
        return self.BOARD_URL.format(url_key=self.url_key, key=team.key)

    def _issue_of(self, operation: str, payload: LinearIssuePayload) -> LinearIssue:
        """Return the issue a mutation wrote.

        Args:
            operation (str): The operation that asks.
            payload (LinearIssuePayload): The payload of the mutation.

        Returns:
            LinearIssue: The issue.

        Raises:
            SEProjectToolRefusedError: When the payload holds no issue.
        """
        if payload.issue is None:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                "Linear returned no issue",
                "Check the call, the token permissions and the workspace.",
            )
        self.logger.debug("Linear returned an issue for %s.", operation)
        return payload.issue

    def _item(self, operation: str, issue: LinearIssue) -> BoardItem:
        """Read an issue as a board item.

        Args:
            operation (str): The operation that asks.
            issue (LinearIssue): The issue.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: When the issue has no roadmap ID.
        """
        self.logger.debug("Reading an issue as an item for %s.", operation)
        item = self.reader.read(issue)
        if item is None:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"The issue {issue.title!r} opens with no roadmap ID",
                "Open the title of the issue with its roadmap ID.",
            )
        return item

    def _next_cursor(self, info: LinearPageInfo) -> Optional[str]:
        """Return the cursor of the next page of a connection.

        Args:
            info (LinearPageInfo): The page information of the connection.

        Returns:
            Optional[str]: The cursor, ``None`` when this was the last page.
        """
        if not info.has_next_page or not info.end_cursor:
            self.logger.debug("The connection has no next page.")
            return None
        return info.end_cursor

    async def _team_states(self, operation: str) -> List[LinearState]:
        """Return the states of the team, in the API's order.

        Args:
            operation (str): The operation that asks.

        Returns:
            List[LinearState]: The states.
        """
        states = (await self._team(operation)).states.nodes
        self.logger.debug("The team has %d states.", len(states))
        return states

    async def _state_id(self, operation: str, name: str) -> str:
        """Return the id of the team state of a name.

        Args:
            operation (str): The operation that asks.
            name (str): The name of the state.

        Returns:
            str: The id, empty when the team has no state of that name.
        """
        for state in await self._team_states(operation):
            if state.name == name:
                return state.id
        self.logger.debug("The team has no state named %r.", name)
        return ""

    async def _node(self, operation: str, tool_id: str) -> LinearIssue:
        """Read one issue.

        Args:
            operation (str): The operation that asks.
            tool_id (str): The id of the issue.

        Returns:
            LinearIssue: The issue.
        """
        self.logger.debug("Reading the issue %s.", tool_id)
        return (
            await self.client.execute(operation, "Issue", LinearGraphqlClient.ISSUE, {"id": tool_id}, LinearIssueAnswer)
        ).issue

    async def _update(self, operation: str, tool_id: str, fields: Dict[str, JsonValue]) -> BoardItem:
        """Send one ``IssueUpdate`` and read its answer.

        Args:
            operation (str): The operation that asks.
            tool_id (str): The id of the issue.
            fields (Dict[str, JsonValue]): The fields to set.

        Returns:
            BoardItem: The updated item.
        """
        self.logger.debug("Updating the issue %s for %s.", tool_id, operation)
        answer = await self.client.execute(
            operation,
            "IssueUpdate",
            LinearGraphqlClient.ISSUE_UPDATE,
            {"id": tool_id, "input": fields},
            LinearIssueUpdateAnswer,
        )
        return self._item(operation, self._issue_of(operation, answer.issue_update))

    async def _label_ids(self, operation: str, names: List[str]) -> List[str]:
        """Return the ids of labels, creating the ones the team lacks.

        Args:
            operation (str): The operation that asks.
            names (List[str]): The names of the labels.

        Returns:
            List[str]: The ids, in the order of the names.

        Raises:
            SEProjectToolRefusedError: When Linear returns no label for a creation.
        """
        team = await self._team(operation)
        ids: List[str] = []
        for name in names:
            if name not in self.labels:
                variables: Dict[str, JsonValue] = {"input": {"teamId": team.id, "name": name}}
                answer = await self.client.execute(
                    operation,
                    "IssueLabelCreate",
                    LinearGraphqlClient.ISSUE_LABEL_CREATE,
                    variables,
                    LinearIssueLabelCreateAnswer,
                )
                label = answer.issue_label_create.issue_label
                if label is None:
                    raise self._unsupported(
                        SEProjectToolRefusedError,
                        operation,
                        f"Linear returned no label for {name!r}",
                        "Check the call, the token permissions and the workspace.",
                    )
                self.labels[name] = label.id
                self.logger.info("Created the Linear label %s.", name)
            ids.append(self.labels[name])
        return ids

    async def _projects(self, operation: str) -> List[LinearProject]:
        """Read the projects of the workspace.

        Args:
            operation (str): The operation that asks.

        Returns:
            List[LinearProject]: The projects.
        """
        self.logger.debug("Reading the projects for %s.", operation)
        projects: List[LinearProject] = []
        cursor: Optional[str] = None
        while True:
            page = (
                await self.client.execute(
                    operation, "Projects", LinearGraphqlClient.PROJECTS, {"after": cursor}, LinearProjectsAnswer
                )
            ).projects
            projects.extend(page.nodes)
            cursor = self._next_cursor(page.page_info)
            if cursor is None:
                break
        return projects

    async def _team_labels(self, operation: str, team: LinearTeam) -> List[LinearLabel]:
        """Read every label of a team, following the pages after the first.

        Args:
            operation (str): The operation that asks.
            team (LinearTeam): The team, with its first page of labels.

        Returns:
            List[LinearLabel]: The labels.
        """
        labels = list(team.labels.nodes)
        cursor = self._next_cursor(team.labels.page_info)
        while cursor is not None:
            variables: Dict[str, JsonValue] = {"id": team.id, "after": cursor}
            holder = (
                await self.client.execute(
                    operation, "TeamLabels", LinearGraphqlClient.TEAM_LABELS, variables, LinearTeamLabelsAnswer
                )
            ).team
            if holder is None:
                self.logger.debug("Linear answers no team, so the labels end here.")
                break
            labels.extend(holder.labels.nodes)
            cursor = self._next_cursor(holder.labels.page_info)
        self.logger.debug("Read %d labels of the team.", len(labels))
        return labels

    async def _issues(self, operation: str) -> List[LinearIssue]:
        """Read every page of the issues of the team.

        Args:
            operation (str): The operation that asks.

        Returns:
            List[LinearIssue]: The issues.
        """
        team_id = (await self._team(operation)).id
        issues: List[LinearIssue] = []
        cursor: Optional[str] = None
        while True:
            variables: Dict[str, JsonValue] = {"teamId": team_id, "after": cursor}
            page = (
                await self.client.execute(
                    operation, "Issues", LinearGraphqlClient.ISSUES, variables, LinearIssuesAnswer
                )
            ).issues
            issues.extend(page.nodes)
            cursor = self._next_cursor(page.page_info)
            if cursor is None:
                break
        self.logger.debug("Read %d issues of the team.", len(issues))
        return issues

    async def _project_id(self, operation: str, milestone: Optional[str]) -> str:
        """Return the id of the Linear project a milestone names.

        Args:
            operation (str): The operation that asks.
            milestone (Optional[str]): The milestone, if any.

        Returns:
            str: The id, empty when there is no such project.
        """
        if not milestone:
            return ""
        try:
            projects = await self._projects(operation)
        except SEProjectToolRefusedError:
            self.logger.debug("Projects are refused, so the milestone is no project.")
            return ""
        for project in projects:
            if project.name == milestone:
                return project.id
        self.logger.debug("No Linear project is named %r.", milestone)
        return ""

    async def _team(self, operation: str) -> LinearTeam:
        """Look the team of the project up, once per adapter.

        Args:
            operation (str): The operation that asks.

        Returns:
            LinearTeam: The team, with its states and labels.

        Raises:
            SEProjectToolRefusedError: When no team key is set, or no team has it.
        """
        if self.team is not None:
            return self.team
        key = self._configured_key()
        if not key:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                "No team key is set in project-management.project",
                "Set project-management.project in harness.yaml to the key of the Linear team.",
            )
        answer = await self.client.execute(operation, "Team", LinearGraphqlClient.TEAM, {"key": key}, LinearTeamAnswer)
        teams = answer.teams.nodes
        if not teams:
            raise self._unsupported(
                SEProjectToolRefusedError,
                operation,
                f"No Linear team has the key {key!r}",
                "Set project-management.project in harness.yaml to the key of a team.",
            )
        self.team = teams[0]
        self.url_key = answer.organization.url_key
        self.labels = {label.name: label.id for label in await self._team_labels(operation, self.team)}
        self.logger.debug("Looked the team %s up.", key)
        return self.team

    async def _users(self) -> List[LinearUser]:
        """Read every page of the users of the workspace.

        Returns:
            List[LinearUser]: The users.
        """
        users: List[LinearUser] = []
        cursor: Optional[str] = None
        while True:
            page = (
                await self.client.execute(
                    "find_account", "Users", LinearGraphqlClient.USERS, {"after": cursor}, LinearUsersAnswer
                )
            ).users
            users.extend(page.nodes)
            cursor = self._next_cursor(page.page_info)
            if cursor is None:
                break
        self.logger.debug("Read %d users of the workspace.", len(users))
        return users

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Return the address of the board, with no call to Linear.

        Returns:
            Optional[str]: The address, ``None`` when no team key is set or the team is not looked up yet.

        Notes:
            - The URL key of the organisation is known only with the team, so ``ensure_project``, or any other
              operation that looks the team up, comes first.
        """
        self.logger.debug("Reading the address of the board.")
        if not self._configured_key() or self.team is None:
            return None
        return self._address(self.team)

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is no state of the team.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing, empty when all exist.
        """
        names = [state.name for state in await self._team_states("check_columns")]
        missing: List[TicketState] = []
        for state in ColumnMapping.STATES:
            column = mapping.column_for(state)
            if column not in names:
                self.logger.warning("State %s has no Linear state named %r.", state.value, column)
                missing.append(state)
        return missing

    async def ensure_project(self) -> ProjectBoard:
        """Find the team of the project.

        Returns:
            ProjectBoard: The team as a board.

        Raises:
            SEProjectToolRefusedError: When no team key is set, or no team has it.
        """
        self.logger.debug("Looking the board up.")
        team = await self._team("ensure_project")
        return ProjectBoard(tool_id=team.id, name=team.name, url=self._address(team))

    async def columns(self) -> List[str]:
        """List the names of the states of the team.

        Returns:
            List[str]: The names, in the API's order.
        """
        return [state.name for state in await self._team_states("columns")]

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> BoardItem:
        """Create one issue, unless one whose title starts with the roadmap id exists.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap id.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            milestone (Optional[str]): The milestone, a Linear project, if any.

        Returns:
            BoardItem: The item, the existing one when there is one.
        """
        for existing in await self.list_items():
            if existing.roadmap_id == roadmap_id:
                self.logger.debug("Item %s exists already.", roadmap_id)
                return existing
        linear_title = title if title.startswith(roadmap_id) else f"{roadmap_id} {title}"
        fields: Dict[str, JsonValue] = {
            "teamId": (await self._team("create_item")).id,
            "title": linear_title,
            "description": body,
            "labelIds": list(await self._label_ids("create_item", labels)),
        }
        project_id = await self._project_id("create_item", milestone)
        if project_id:
            fields["projectId"] = project_id
        answer = await self.client.execute(
            "create_item", "IssueCreate", LinearGraphqlClient.ISSUE_CREATE, {"input": fields}, LinearIssueCreateAnswer
        )
        item = self._item("create_item", self._issue_of("create_item", answer.issue_create))
        self.logger.info("Created the issue %s.", roadmap_id)
        return item

    async def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> BoardItem:
        """Update one issue, keeping its labels and its assignee.

        Args:
            tool_id (str): The id of the issue.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels to add.

        Returns:
            BoardItem: The item.
        """
        self.logger.debug("Updating the item %s.", tool_id)
        node = await self._node("update_item", tool_id)
        current = [label.id for label in node.labels.nodes]
        roadmap_id = self.reader.roadmap_id(node.title)
        linear_title = title if roadmap_id is None or title.startswith(roadmap_id) else f"{roadmap_id} {title}"
        wanted = [label_id for label_id in await self._label_ids("update_item", labels) if label_id not in current]
        fields: Dict[str, JsonValue] = {"title": linear_title, "description": body, "labelIds": list(current + wanted)}
        return await self._update("update_item", tool_id, fields)

    async def read_item(self, tool_id: str) -> BoardItem:
        """Read one issue.

        Args:
            tool_id (str): The id of the issue.

        Returns:
            BoardItem: The item.
        """
        return self._item("read_item", await self._node("read_item", tool_id))

    async def list_items(self) -> List[BoardItem]:
        """List the issues of the team that open with a roadmap ID.

        Returns:
            List[BoardItem]: The items.
        """
        self.logger.debug("Listing the items.")
        items = [self.reader.read(node) for node in await self._issues("list_items")]
        return [item for item in items if item is not None]

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> ItemLink:
        """Link two issues, as a parent or as a blocking relation.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The id of the issue the link starts from.
            to_id (str): The id of the issue the link points to.

        Returns:
            ItemLink: The link, with ``exact`` false for an item linked to itself.
        """
        if from_id == to_id:
            self.logger.warning("Item %s cannot be linked to itself.", from_id)
            return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=self.SELF_LINK, exact=False)
        match kind:
            case LinkKind.PARENT:
                await self._update("link", from_id, {"parentId": to_id})
                tool_link = self.PARENT_LINK
            case LinkKind.BLOCKED_BY:
                fields: Dict[str, JsonValue] = {"issueId": to_id, "relatedIssueId": from_id, "type": self.BLOCKS_LINK}
                await self.client.execute(
                    "link",
                    "IssueRelationCreate",
                    LinearGraphqlClient.ISSUE_RELATION_CREATE,
                    {"input": fields},
                    LinearIssueRelationCreateAnswer,
                )
                tool_link = self.BLOCKS_LINK
        self.logger.info("Linked %s to %s as %s.", from_id, to_id, tool_link)
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=tool_link, exact=True)

    async def move_item(self, tool_id: str, state: TicketState) -> BoardItem:
        """Move one issue to the Linear state of a ticket state, keeping the assignee.

        Args:
            tool_id (str): The id of the issue.
            state (TicketState): The state to move to.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolColumnError: When there is no mapping, or the team has no state of the column.
            SEProjectToolTransitionError: When Linear forbids the move.
        """
        self.logger.debug("Moving the item %s to %s.", tool_id, state.value)
        if self.mapping is None:
            raise self._unsupported(
                SEProjectToolColumnError,
                "move_item",
                "No column mapping is set",
                "Set the columns of the ticket states in harness.yaml.",
            )
        column = self.mapping.column_for(state)
        state_id = await self._state_id("move_item", column)
        if not state_id:
            raise self._unsupported(
                SEProjectToolColumnError,
                "move_item",
                f"The state {state.value} has no Linear state named {column!r}",
                "Create the state in Linear, or map the state to another column.",
            )
        try:
            await self._update("move_item", tool_id, {"stateId": state_id})
        except SEProjectToolRefusedError as error:
            current = (await self._node("move_item", tool_id)).state.name
            names = ", ".join(item.name for item in await self._team_states("move_item"))
            raise self._unsupported(
                SEProjectToolTransitionError,
                "move_item",
                f"Linear forbids the move from {current!r} to {column!r}. The states of the team are {names}",
                "Move the issue through the states its workflow allows.",
            ) from error
        return await self.read_item(tool_id)

    async def close_item(self, tool_id: str) -> BoardItem:
        """Close one issue, keeping the assignee.

        Args:
            tool_id (str): The id of the issue.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: When the team has no state to close an issue with.
        """
        self.logger.debug("Closing the item %s.", tool_id)
        state_id = await self._state_id("close_item", self.mapping.done) if self.mapping is not None else ""
        if not state_id:
            completed = [state for state in await self._team_states("close_item") if state.type == "completed"]
            state_id = completed[0].id if completed else ""
        if not state_id:
            raise self._unsupported(
                SEProjectToolRefusedError,
                "close_item",
                "The team has no state of type completed",
                "Add a completed state to the Linear team.",
            )
        return await self._update("close_item", tool_id, {"stateId": state_id})

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create the Linear project of a phase unless it exists.

        Args:
            name (str): The name of the phase.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when Linear refuses projects.
        """
        try:
            if any(project.name == name for project in await self._projects("ensure_milestone")):
                self.logger.debug("The Linear project %s exists already.", name)
                return None
            team_id = (await self._team("ensure_milestone")).id
            variables: Dict[str, JsonValue] = {"input": {"name": name, "teamIds": [team_id]}}
            await self.client.execute(
                "ensure_milestone",
                "ProjectCreate",
                LinearGraphqlClient.PROJECT_CREATE,
                variables,
                LinearProjectCreateAnswer,
            )
        except SEProjectToolRefusedError:
            await self.ensure_labels([name])
            return self._degrade(
                "ensure_milestone",
                "Linear refused the project, so the phase is kept as a label",
                "Label the issues of the phase with its name.",
            )
        self.logger.info("Created the phase %s as a Linear project.", name)
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Complete the Linear project of a phase.

        Args:
            name (str): The name of the phase.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when there is no such project.
        """
        try:
            for project in await self._projects("close_milestone"):
                if project.name == name:
                    variables: Dict[str, JsonValue] = {
                        "id": project.id,
                        "input": {"state": "completed"},
                    }
                    await self.client.execute(
                        "close_milestone",
                        "ProjectUpdate",
                        LinearGraphqlClient.PROJECT_UPDATE,
                        variables,
                        LinearProjectUpdateAnswer,
                    )
                    self.logger.info("Completed the Linear project %s.", name)
                    return None
        except SEProjectToolRefusedError:
            self.logger.debug("Projects are refused, so %s cannot be completed.", name)
        return self._degrade(
            "close_milestone",
            "Linear has no project of that name to complete",
            "Close the phase by hand.",
        )

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the team lacks.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: Always ``None``, as Linear has labels.
        """
        self.logger.debug("Ensuring %d labels.", len(labels))
        await self._label_ids("ensure_labels", labels)
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> BoardItem:
        """Assign one issue to an account, unless another account holds it.

        Args:
            tool_id (str): The id of the issue.
            account (ToolAccount): The account to assign.

        Returns:
            BoardItem: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: When another account holds the issue.
        """
        item = await self.read_item(tool_id)
        holder = item.assignee
        if holder is not None and holder.id == account.id:
            self.logger.debug("Item %s is held by the account already.", tool_id)
            return item
        if holder is not None:
            raise self._unsupported(
                SEProjectToolClaimedError,
                "assign",
                f"The issue is held by {holder.display_name} ({holder.id})",
                "Ask the holder to release it first.",
            )
        return await self._update("assign", tool_id, {"assigneeId": account.id})

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of one issue.

        Args:
            tool_id (str): The id of the issue.

        Returns:
            Optional[Degradation]: Always ``None``, as Linear has assignees.
        """
        self.logger.debug("Removing the assignee of %s.", tool_id)
        await self._update("unassign", tool_id, {"assigneeId": None})
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the active user of a handle.

        Args:
            handle (str): The display name, the email or the local part of the email.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when there is none.
        """
        wanted = handle.casefold()
        for user in await self._users():
            known = {user.display_name, user.email, user.email.split("@")[0]}
            if user.active and wanted in {name.casefold() for name in known if name}:
                return ToolAccount(id=user.id, display_name=user.name, handle=handle)
        self.logger.warning("No active Linear user matches the handle %s.", handle)
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one issue.

        Args:
            tool_id (str): The id of the issue.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: Always ``None``, as Linear has labels.
        """
        labels = (await self._node("remove_label", tool_id)).labels.nodes
        kept = [node.id for node in labels if node.name != label]
        if len(kept) == len(labels):
            self.logger.debug("Item %s has no label %s.", tool_id, label)
            return None
        await self._update("remove_label", tool_id, {"labelIds": list(kept)})
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one issue, where one fingerprint gives one issue.

        Args:
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint of the issue.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one when the fingerprint is known.
        """
        marker = self.FINGERPRINT_MARKER.format(fingerprint=fingerprint)
        node = next((issue for issue in await self._issues("file_issue") if marker in (issue.description or "")), None)
        if node is None:
            fields: Dict[str, JsonValue] = {
                "teamId": (await self._team("file_issue")).id,
                "title": title,
                "description": f"{body}\n\n{marker}",
                "labelIds": list(await self._label_ids("file_issue", labels)),
            }
            answer = await self.client.execute(
                "file_issue",
                "IssueCreate",
                LinearGraphqlClient.ISSUE_CREATE,
                {"input": fields},
                LinearIssueCreateAnswer,
            )
            node = self._issue_of("file_issue", answer.issue_create)
            self.logger.info("Filed the issue of the fingerprint %s.", fingerprint)
        return FiledIssue(
            tool_id=node.id,
            url=node.url or None,
            fingerprint=fingerprint,
            kind=kind,
        )

    async def check_access(self) -> AccessCheck:
        """Check the account of the token, and that the team answers.

        Returns:
            AccessCheck: The account, with the permissions granted and needed.
        """
        self.logger.debug("Checking the access of the token.")
        viewer = (
            await self.client.execute("check_access", "Viewer", LinearGraphqlClient.VIEWER, {}, LinearViewerAnswer)
        ).viewer
        await self._team("check_access")
        account = ToolAccount(id=viewer.id, display_name=viewer.name)
        return AccessCheck(account=account, granted=list(self.NEEDED_PERMISSIONS), needed=list(self.NEEDED_PERMISSIONS))
