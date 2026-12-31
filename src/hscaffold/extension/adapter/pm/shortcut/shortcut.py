from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, NoReturn, Optional, Tuple, Type, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.shortcut.reader.reader import ShortcutStoryReader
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
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class ShortcutAdapter(ProjectToolAdapter):
    """The project-management interface (I-T04-01) on Shortcut, one team and its workflow as the board.

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``shortcut``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What Shortcut does natively, milestones left out.
        NEEDED_PERMISSIONS (ClassVar[Tuple[str, ...]]): The permissions the token needs.
        FINGERPRINT_MARKER (ClassVar[str]): The line of a filed issue that holds its fingerprint.
        EPIC_LINK (ClassVar[str]): The name of the parent link to a Shortcut epic.
        BLOCKS_LINK (ClassVar[str]): The verb of a blocked-by link.
        RELATES_LINK (ClassVar[str]): The verb of the closest equivalent of a parent link between stories.
        SELF_LINK (ClassVar[str]): The name given to a link of an item to itself, which is not made.
        BOARD_URL (ClassVar[str]): The address of the board, with the slug of the workspace.
        ITEM_TYPE (ClassVar[str]): The story type of a board item.
        BUG_TYPE (ClassVar[str]): The story type of a filed bug.
        ISSUE_TYPE (ClassVar[str]): The story type of any other filed issue.
        client (ShortcutRestClient): The client of the Shortcut REST API.
        reader (ShortcutStoryReader): Reads a story as a board item.
        team (Dict[str, JsonValue]): The group of the project, empty until it is looked up.
        workflow (Dict[str, JsonValue]): The workflow of the team, empty until it is looked up.
        board_address (Optional[str]): The address of the board, ``None`` until ``ensure_project`` finds it.
        logger (Logger): Logger of the adapter.

    Notes:
        - **The token is never logged or returned**: the client holds it.
        - The team and its workflow are looked up once per adapter.
    """

    ID: ClassVar[str] = "shortcut"
    DISPLAY_NAME: ClassVar[str] = "Shortcut"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {
            PmCapability.ASSIGNEES,
            PmCapability.BLOCKED_BY_LINKS,
            PmCapability.LABELS,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        }
    )
    NEEDED_PERMISSIONS: ClassVar[Tuple[str, ...]] = ("read", "write")
    FINGERPRINT_MARKER: ClassVar[str] = "hscaffold-fingerprint: {fingerprint}"
    EPIC_LINK: ClassVar[str] = "epic"
    BLOCKS_LINK: ClassVar[str] = "blocks"
    RELATES_LINK: ClassVar[str] = "relates to"
    SELF_LINK: ClassVar[str] = "none"
    BOARD_URL: ClassVar[str] = "https://app.shortcut.com/{url_slug}"
    ITEM_TYPE: ClassVar[str] = "feature"
    BUG_TYPE: ClassVar[str] = "bug"
    ISSUE_TYPE: ClassVar[str] = "chore"

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        client: Optional[ShortcutRestClient] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter, which makes no call and reads no credential.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            client (Optional[ShortcutRestClient]): The client, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.client = client if client else ShortcutRestClient()
        self.reader = ShortcutStoryReader(mapping)
        self.team: Dict[str, JsonValue] = {}
        self.workflow: Dict[str, JsonValue] = {}
        self.board_address: Optional[str] = None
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
        self.logger.error("Shortcut cannot do %s.", operation)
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
            f"Shortcut answered {operation} with something that is not an object.",
            "Check the address of Shortcut.",
        )

    def _array(self, operation: str, value: JsonValue) -> List[JsonValue]:
        """Return an answer as a list.

        Args:
            operation (str): The operation that asked.
            value (JsonValue): The answer.

        Returns:
            List[JsonValue]: The list.

        Raises:
            SEProjectToolRefusedError: If the answer is not a list.
        """
        self.logger.debug("Checking that the answer of %s is a list.", operation)
        if isinstance(value, list):
            return value
        return self._fail(
            SEProjectToolRefusedError,
            operation,
            f"Shortcut answered {operation} with something that is not a list.",
            "Check the address of Shortcut.",
        )

    def _objects(self, operation: str, value: JsonValue) -> List[Dict[str, JsonValue]]:
        """Return an answer as a list of objects.

        Args:
            operation (str): The operation that asked.
            value (JsonValue): The answer.

        Returns:
            List[Dict[str, JsonValue]]: The objects.
        """
        return [self._object(operation, entry) for entry in self._array(operation, value)]

    def _text(self, entry: Dict[str, JsonValue], key: str) -> str:
        """Return a text field of an object, empty when it has none.

        Args:
            entry (Dict[str, JsonValue]): The object.
            key (str): The field.

        Returns:
            str: The text.
        """
        self.logger.debug("Reading the text field %s.", key)
        value = entry.get(key)
        return value if isinstance(value, str) else ""

    def _position(self, state: Dict[str, JsonValue]) -> int:
        """Return the position of a workflow state.

        Args:
            state (Dict[str, JsonValue]): The workflow state.

        Returns:
            int: The position, ``0`` when it has none.
        """
        self.logger.debug("Reading the position of a workflow state.")
        value = state.get("position")
        return value if isinstance(value, int) and not isinstance(value, bool) else 0

    def _id_names(self, entries: List[Dict[str, JsonValue]]) -> Dict[int, str]:
        """Index the names of objects by their integer id.

        Args:
            entries (List[Dict[str, JsonValue]]): The objects.

        Returns:
            Dict[int, str]: The names by id.
        """
        names: Dict[int, str] = {}
        for entry in entries:
            entry_id = entry.get("id")
            if isinstance(entry_id, int) and not isinstance(entry_id, bool):
                names[entry_id] = self._text(entry, "name")
        self.logger.debug("Indexed %d names.", len(names))
        return names

    def _story_path(self, operation: str, tool_id: str) -> str:
        """Return the path of a story.

        Args:
            operation (str): The operation that asked.
            tool_id (str): The id of the story.

        Returns:
            str: The path.

        Raises:
            SEProjectToolRefusedError: If the id is not a decimal number.
        """
        self.logger.debug("Building the path of story %s for %s.", tool_id, operation)
        if tool_id.isascii() and tool_id.isdecimal():
            return f"/stories/{tool_id}"
        return self._fail(
            SEProjectToolRefusedError,
            operation,
            f"The Shortcut story id {tool_id!r} is not a number.",
            "Give the id of a Shortcut story.",
        )

    def _named(self, states: List[Dict[str, JsonValue]], name: str) -> Optional[JsonValue]:
        """Return the id of the workflow state of a name.

        Args:
            states (List[Dict[str, JsonValue]]): The workflow states.
            name (str): The name of the state.

        Returns:
            Optional[JsonValue]: The id, or ``None`` when no state has that name.
        """
        for state in states:
            if self._text(state, "name") == name:
                return state.get("id")
        self.logger.debug("No workflow state is named %s.", name)
        return None

    def _label_names(self, story: Dict[str, JsonValue]) -> List[str]:
        """Return the names of the labels of a story.

        Args:
            story (Dict[str, JsonValue]): The story.

        Returns:
            List[str]: The label names.
        """
        self.logger.debug("Reading the labels of a story.")
        names: List[str] = []
        for label in self._array("labels", story.get("labels")):
            if isinstance(label, dict) and self._text(label, "name"):
                names.append(self._text(label, "name"))
        return names

    def _refs(self, names: List[str]) -> List[JsonValue]:
        """Return label names as the label references Shortcut takes.

        Args:
            names (List[str]): The label names.

        Returns:
            List[JsonValue]: The references.
        """
        return [{"name": name} for name in names]

    async def _load(self, operation: str) -> None:
        """Look up the team of the project and its workflow, once.

        Args:
            operation (str): The operation that needs them.

        Raises:
            SEProjectToolRefusedError: If no team is set, it does not exist or it has no workflow.
        """
        if self.team:
            return
        name = self.project.project.strip() if self.project is not None and self.project.project else ""
        if not name:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                "No Shortcut team is set in project-management.project.",
                "Set project-management.project to the name or mention name of a Shortcut team.",
            )
        found: Optional[Dict[str, JsonValue]] = None
        for group in self._objects(operation, await self.client.request(operation, "GET", "/groups")):
            names = (self._text(group, "mention_name").lower(), self._text(group, "name").lower())
            if group.get("archived") is not True and name.lower() in names:
                found = group
                break
        if found is None:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                f"No Shortcut team is named {name!r}.",
                "Set project-management.project to the name or mention name of a Shortcut team.",
            )
        workflow_ids = self._array(operation, found.get("workflow_ids"))
        workflows = self._objects(operation, await self.client.request(operation, "GET", "/workflows"))
        for workflow in workflows:
            if workflow_ids and workflow.get("id") == workflow_ids[0]:
                self.team = found
                self.workflow = workflow
                self.logger.debug("Found the Shortcut team %s and its workflow.", name)
                return
        self._fail(
            SEProjectToolRefusedError,
            operation,
            f"The Shortcut team {name!r} has no workflow.",
            "Give the team a workflow in Shortcut.",
        )

    async def _states(self, operation: str) -> List[Dict[str, JsonValue]]:
        """Return the states of the workflow of the team, by position.

        Args:
            operation (str): The operation that needs them.

        Returns:
            List[Dict[str, JsonValue]]: The workflow states.
        """
        self.logger.debug("Reading the workflow states for %s.", operation)
        await self._load(operation)
        states = self._objects(operation, self.workflow.get("states"))
        return sorted(states, key=self._position)

    async def _state_names(self, operation: str) -> Dict[int, str]:
        """Return the names of the workflow states by id.

        Args:
            operation (str): The operation that needs them.

        Returns:
            Dict[int, str]: The names by id.
        """
        return self._id_names(await self._states(operation))

    async def _start_state(self, operation: str) -> JsonValue:
        """Return the id of the state a new story starts in.

        Args:
            operation (str): The operation that needs it.

        Returns:
            JsonValue: The id of the state named by the backlog column when it exists, else of the first state.

        Raises:
            SEProjectToolRefusedError: If the workflow has no state.
        """
        self.logger.debug("Choosing the state a new story starts in for %s.", operation)
        states = await self._states(operation)
        if self.mapping is not None:
            named = self._named(states, self.mapping.backlog)
            if named is not None:
                return named
        if not states:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                "The workflow of the Shortcut team has no state.",
                "Give the workflow a state in Shortcut.",
            )
        return states[0].get("id")

    async def _search(self, operation: str, with_description: bool = False) -> List[Dict[str, JsonValue]]:
        """Return the stories of the team that are not archived.

        Args:
            operation (str): The operation that needs them.
            with_description (bool): Whether the answer must hold each story's description.

        Returns:
            List[Dict[str, JsonValue]]: The stories.
        """
        self.logger.debug("Searching the stories of the team for %s.", operation)
        await self._load(operation)
        body: Dict[str, JsonValue] = {"group_id": self.team.get("id"), "archived": False}
        if with_description:
            body["includes_description"] = True
        return self._objects(operation, await self.client.request(operation, "POST", "/stories/search", body))

    async def _members(self, operation: str) -> List[Dict[str, JsonValue]]:
        """Return the members of the workspace.

        Args:
            operation (str): The operation that needs them.

        Returns:
            List[Dict[str, JsonValue]]: The members.
        """
        return self._objects(operation, await self.client.request(operation, "GET", "/members"))

    async def _fetch(self, operation: str, tool_id: str) -> Dict[str, JsonValue]:
        """Read one story.

        Args:
            operation (str): The operation that needs it.
            tool_id (str): The id of the story.

        Returns:
            Dict[str, JsonValue]: The story.
        """
        return self._object(
            operation, await self.client.request(operation, "GET", self._story_path(operation, tool_id))
        )

    async def _convert(
        self, operation: str, entries: List[Dict[str, JsonValue]], stories: List[Dict[str, JsonValue]]
    ) -> List[BoardItem]:
        """Read stories as board items, skipping those with no roadmap ID.

        Args:
            operation (str): The operation that needs them.
            entries (List[Dict[str, JsonValue]]): The stories to read.
            stories (List[Dict[str, JsonValue]]): The stories of the team, which name the blockers.

        Returns:
            List[BoardItem]: The items.
        """
        states = await self._state_names(operation)
        members: Dict[str, str] = {}
        for member in await self._members(operation):
            profile = self._object(operation, member.get("profile"))
            members[self._text(member, "id")] = self._text(profile, "name")
        epics = self._id_names(self._objects(operation, await self.client.request(operation, "GET", "/epics")))
        names = self._id_names(stories + entries)
        items: List[BoardItem] = []
        for entry in entries:
            item = self.reader.read(entry, states, members, epics, names)
            if item is not None:
                items.append(item)
        self.logger.debug("Read %d of %d stories as items.", len(items), len(entries))
        return items

    async def _item(self, operation: str, tool_id: str) -> BoardItem:
        """Read one story as a board item.

        Args:
            operation (str): The operation that needs it.
            tool_id (str): The id of the story.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: If the story name opens with no roadmap ID.
        """
        self.logger.debug("Reading story %s as an item for %s.", tool_id, operation)
        story = await self._fetch(operation, tool_id)
        items = await self._convert(operation, [story], await self._search(operation))
        if not items:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                f"The Shortcut story {tool_id} has a name that opens with no roadmap ID.",
                "Name the story after its roadmap ID.",
            )
        return items[0]

    async def _objective_of(self, operation: str, name: str) -> Optional[Dict[str, JsonValue]]:
        """Find the objective of a name.

        Args:
            operation (str): The operation that needs it.
            name (str): The name of the objective.

        Returns:
            Optional[Dict[str, JsonValue]]: The objective, or ``None``.
        """
        for objective in self._objects(operation, await self.client.request(operation, "GET", "/objectives")):
            if self._text(objective, "name") == name:
                return objective
        self.logger.debug("No Shortcut objective is named %s.", name)
        return None

    async def _objective_ids(self, operation: str, milestone: Optional[str]) -> List[JsonValue]:
        """Return the id of the objective of a milestone, when there is one.

        Args:
            operation (str): The operation that needs it.
            milestone (Optional[str]): The name of the milestone.

        Returns:
            List[JsonValue]: The id, or nothing when there is no milestone, no such objective or no objectives.
        """
        if milestone is None:
            return []
        try:
            objective = await self._objective_of(operation, milestone)
        except SEProjectToolRefusedError:
            self.logger.debug("Objectives are refused, so the epic carries none.")
            return []
        return [objective.get("id")] if objective is not None else []

    async def _epic_id(self, operation: str, name: str, body: str, milestone: Optional[str]) -> JsonValue:
        """Find the Shortcut epic of an epic item, or create it.

        Args:
            operation (str): The operation that needs it.
            name (str): The name of the story of the epic item.
            body (str): The description of the epic item.
            milestone (Optional[str]): The objective the epic belongs to, if any.

        Returns:
            JsonValue: The id of the epic.

        Raises:
            SEProjectToolRefusedError: If the name opens with no roadmap ID.
        """
        roadmap_id = self.reader.roadmap_id(name)
        if roadmap_id is None:
            self._fail(
                SEProjectToolRefusedError,
                operation,
                f"The Shortcut story name {name!r} opens with no roadmap ID.",
                "Name the story after its roadmap ID.",
            )
        for epic in self._objects(operation, await self.client.request(operation, "GET", "/epics")):
            if self.reader.roadmap_id(self._text(epic, "name")) == roadmap_id:
                return epic.get("id")
        await self._load(operation)
        group_ids: List[JsonValue] = [self.team.get("id")]
        payload: Dict[str, JsonValue] = {"name": name, "description": body, "group_ids": group_ids}
        objective_ids = await self._objective_ids(operation, milestone)
        if objective_ids:
            payload["objective_ids"] = objective_ids
        created = self._object(operation, await self.client.request(operation, "POST", "/epics", payload))
        self.logger.info("Created the Shortcut epic of %s.", roadmap_id)
        return created.get("id")

    async def _story_body(
        self, operation: str, name: str, body: str, labels: List[str], story_type: str
    ) -> Dict[str, JsonValue]:
        """Build the body of a new story.

        Args:
            operation (str): The operation that needs it.
            name (str): The name of the story.
            body (str): The description of the story.
            labels (List[str]): The labels of the story.
            story_type (str): The type of the story.

        Returns:
            Dict[str, JsonValue]: The body.
        """
        return {
            "name": name,
            "description": body,
            "group_id": self.team.get("id"),
            "workflow_state_id": await self._start_state(operation),
            "story_type": story_type,
            "labels": self._refs(labels),
        }

    async def _state_label(self, operation: str, story: Dict[str, JsonValue]) -> str:
        """Return the name of the workflow state of a story.

        Args:
            operation (str): The operation that needs it.
            story (Dict[str, JsonValue]): The story.

        Returns:
            str: The name, ``unknown`` when it has none.
        """
        self.logger.debug("Reading the workflow state of a story for %s.", operation)
        state_id = story.get("workflow_state_id")
        if isinstance(state_id, int) and not isinstance(state_id, bool):
            return (await self._state_names(operation)).get(state_id, "unknown")
        return "unknown"

    async def _link_parent(self, from_id: str, to_id: str) -> ItemLink:
        """Make a parent link, as a Shortcut epic when the parent is an epic item.

        Args:
            from_id (str): The id of the child story.
            to_id (str): The id of the parent story.

        Returns:
            ItemLink: The link.
        """
        parent = await self._fetch("link", to_id)
        name = self._text(parent, "name")
        roadmap_id = self.reader.roadmap_id(name)
        if roadmap_id is not None and roadmap_id.startswith("E"):
            epic_id = await self._epic_id("link", name, self._text(parent, "description"), None)
            await self.client.request("link", "PUT", self._story_path("link", from_id), {"epic_id": epic_id})
            self.logger.info("Put story %s in the epic of %s.", from_id, roadmap_id)
            return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link=self.EPIC_LINK, exact=True)
        body: Dict[str, JsonValue] = {
            "subject_id": int(from_id),
            "object_id": int(to_id),
            "verb": self.RELATES_LINK,
        }
        await self.client.request("link", "POST", "/story-links", body)
        self.logger.warning("Shortcut has no parent link between stories: %s relates to %s instead.", from_id, to_id)
        return ItemLink(kind=LinkKind.PARENT, from_id=from_id, to_id=to_id, tool_link=self.RELATES_LINK, exact=False)

    async def _link_blocked_by(self, from_id: str, to_id: str) -> ItemLink:
        """Make a blocked-by link, as a ``blocks`` link from the blocker.

        Args:
            from_id (str): The id of the blocked story.
            to_id (str): The id of the blocking story.

        Returns:
            ItemLink: The link.
        """
        self._story_path("link", from_id)
        self._story_path("link", to_id)
        body: Dict[str, JsonValue] = {"subject_id": int(to_id), "object_id": int(from_id), "verb": self.BLOCKS_LINK}
        await self.client.request("link", "POST", "/story-links", body)
        self.logger.info("Story %s now blocks story %s.", to_id, from_id)
        return ItemLink(kind=LinkKind.BLOCKED_BY, from_id=from_id, to_id=to_id, tool_link=self.BLOCKS_LINK, exact=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Give the address of the board that ``ensure_project`` found, with no call.

        Returns:
            Optional[str]: The address, ``None`` until ``ensure_project`` has found the team.
        """
        self.logger.debug("The board address is known: %s.", self.board_address is not None)
        return self.board_address

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the member the token belongs to, and the team.

        Returns:
            Union[AccessCheck, Degradation]: The member, with the permissions granted and needed.
        """
        member = self._object("check_access", await self.client.request("check_access", "GET", "/member"))
        await self._load("check_access")
        account = ToolAccount(id=self._text(member, "id"), display_name=self._text(member, "name"))
        self.logger.info("Checked the access of Shortcut member %s.", account.id)
        return AccessCheck(account=account, granted=list(self.NEEDED_PERMISSIONS), needed=list(self.NEEDED_PERMISSIONS))

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the team as the project board, which is never created.

        Returns:
            Union[ProjectBoard, Degradation]: The team and the address of the workspace.
        """
        member = self._object("ensure_project", await self.client.request("ensure_project", "GET", "/member"))
        await self._load("ensure_project")
        workspace = self._object("ensure_project", member.get("workspace2"))
        url = self.BOARD_URL.format(url_slug=self._text(workspace, "url_slug"))
        board = ProjectBoard(tool_id=str(self.team.get("id")), name=self._text(self.team, "name"), url=url)
        self.board_address = board.url
        self.logger.info("Found the Shortcut team %s.", board.name)
        return board

    async def columns(self) -> Union[List[str], Degradation]:
        """List the names of the states of the workflow, by position.

        Returns:
            Union[List[str], Degradation]: The names.
        """
        names = [self._text(state, "name") for state in await self._states("columns")]
        self.logger.debug("The workflow has %d states.", len(names))
        return names

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is no state of the workflow.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing.
        """
        names = {self._text(state, "name") for state in await self._states("check_columns")}
        missing: List[TicketState] = []
        for state in ColumnMapping.STATES:
            column = mapping.column_for(state)
            if column not in names:
                self.logger.warning("The %s state maps to %s, which is no state of the workflow.", state.value, column)
                missing.append(state)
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
        """Create one story, unless one of that roadmap ID exists.

        Args:
            kind (BoardItemKind): The kind of item, each of which is one story.
            roadmap_id (str): The roadmap ID.
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels.
            milestone (Optional[str]): The objective of the epic of an epic item, never stored on the story.

        Returns:
            Union[BoardItem, Degradation]: The item, the existing one when there is one.
        """
        name = title if title.startswith(roadmap_id) else f"{roadmap_id} {title}"
        for existing in await self.list_items():
            if existing.roadmap_id == roadmap_id:
                self.logger.info("Found the existing story of %s.", roadmap_id)
                return existing
        payload = await self._story_body("create_item", name, body, labels, self.ITEM_TYPE)
        created = self._object("create_item", await self.client.request("create_item", "POST", "/stories", payload))
        match kind:
            case BoardItemKind.EPIC:
                await self._epic_id("create_item", name, body, milestone)
            case BoardItemKind.PHASE | BoardItemKind.TICKET:
                self.logger.debug("%s is one story and has no Shortcut epic.", roadmap_id)
        self.logger.info("Created the story of %s.", roadmap_id)
        return await self._item("create_item", str(created.get("id")))

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Update one story, keeping the labels and the owner a person added.

        Args:
            tool_id (str): The id of the story.
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        story = await self._fetch("update_item", tool_id)
        names = self._label_names(story)
        merged = names + [label for label in labels if label not in names]
        current = self.reader.roadmap_id(self._text(story, "name"))
        name = title if self.reader.roadmap_id(title) or current is None else f"{current} {title}"
        payload: Dict[str, JsonValue] = {"name": name, "description": body, "labels": self._refs(merged)}
        await self.client.request("update_item", "PUT", self._story_path("update_item", tool_id), payload)
        self.logger.info("Updated story %s.", tool_id)
        return await self._item("update_item", tool_id)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one story as an item.

        Args:
            tool_id (str): The id of the story.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        item = await self._item("read_item", tool_id)
        self.logger.debug("Read story %s.", tool_id)
        return item

    async def list_items(self) -> List[BoardItem]:
        """List the items of the team, leaving out the stories with no roadmap ID.

        Returns:
            List[BoardItem]: The items.
        """
        stories = await self._search("list_items")
        items = await self._convert("list_items", stories, stories)
        self.logger.debug("Listed %d items.", len(items))
        return items

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two stories, with the closest equivalent when Shortcut has no such link.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The id of the story the link starts from.
            to_id (str): The id of the story the link points to.

        Returns:
            Union[ItemLink, Degradation]: The link, with ``exact`` false for the closest equivalent.
        """
        if from_id == to_id:
            self.logger.warning("Story %s cannot be linked to itself.", from_id)
            return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=self.SELF_LINK, exact=False)
        match kind:
            case LinkKind.PARENT:
                return await self._link_parent(from_id, to_id)
            case LinkKind.BLOCKED_BY:
                return await self._link_blocked_by(from_id, to_id)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move one story to the workflow state of the column of a state.

        Args:
            tool_id (str): The id of the story.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolTransitionError: If the workflow forbids the move.
        """
        if self.mapping is None:
            self._fail(
                SEProjectToolColumnError,
                "move_item",
                "No column mapping is set.",
                "Map the columns in harness.yaml.",
            )
        column = self.mapping.column_for(state)
        states = await self._states("move_item")
        state_id = self._named(states, column)
        if state_id is None:
            self._fail(
                SEProjectToolColumnError,
                "move_item",
                f"The {state.value} state maps to {column}, which is no state of the workflow.",
                "Map the state to a state of the workflow.",
            )
        path = self._story_path("move_item", tool_id)
        try:
            await self.client.request("move_item", "PUT", path, {"workflow_state_id": state_id})
        except SEProjectToolRefusedError as error:
            current = await self._state_label("move_item", await self._fetch("move_item", tool_id))
            names = ", ".join(self._text(entry, "name") for entry in states)
            self.logger.error("Shortcut refused to move story %s from %s to %s.", tool_id, current, column)
            raise self._error(
                SEProjectToolTransitionError,
                "move_item",
                f"The workflow does not allow a move from {current} to {column}.",
                f"Move the story to a state the workflow allows: {names}.",
            ) from error
        self.logger.info("Moved story %s to %s.", tool_id, column)
        return await self._item("move_item", tool_id)

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one story, keeping its owner.

        Args:
            tool_id (str): The id of the story.

        Returns:
            Union[BoardItem, Degradation]: The item, closed.
        """
        states = await self._states("close_item")
        state_id: Optional[JsonValue] = None
        if self.mapping is not None:
            state_id = self._named(states, self.mapping.done)
        if state_id is None:
            done = [state for state in states if state.get("type") == "done"]
            if not done:
                self._fail(
                    SEProjectToolRefusedError,
                    "close_item",
                    "The workflow of the Shortcut team has no done state.",
                    "Give the workflow a state of type done in Shortcut.",
                )
            state_id = done[0].get("id")
        await self.client.request(
            "close_item", "PUT", self._story_path("close_item", tool_id), {"workflow_state_id": state_id}
        )
        self.logger.info("Closed story %s.", tool_id)
        return await self._item("close_item", tool_id)

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create the objective of a phase unless it exists, or keep the phase as a label.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when the workspace has no objectives.
        """
        try:
            if await self._objective_of("ensure_milestone", name) is None:
                body: Dict[str, JsonValue] = {"name": name, "description": ""}
                await self.client.request("ensure_milestone", "POST", "/objectives", body)
                self.logger.info("The phase %s is a Shortcut objective.", name)
            return None
        except SEProjectToolRefusedError:
            await self.ensure_labels([name])
            return self._degrade(
                "ensure_milestone",
                "The workspace has no objectives and the phase is kept as a label",
                f"Use the label {name} to group the phase.",
            )

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Set the objective of a phase to done.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when there is no such objective.
        """
        try:
            objective = await self._objective_of("close_milestone", name)
        except SEProjectToolRefusedError:
            objective = None
        if objective is None:
            return self._degrade(
                "close_milestone",
                "The workspace has no objective of that name",
                f"Close the phase {name} by hand.",
            )
        path = f"/objectives/{objective.get('id')}"
        await self.client.request("close_milestone", "PUT", path, {"state": "done"})
        self.logger.info("Closed the objective %s.", name)
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the workspace lacks.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        known = {
            self._text(label, "name")
            for label in self._objects("ensure_labels", await self.client.request("ensure_labels", "GET", "/labels"))
        }
        for label in labels:
            if label not in known:
                await self.client.request("ensure_labels", "POST", "/labels", {"name": label})
                known.add(label)
                self.logger.info("Created the label %s.", label)
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign one story to an account, unless another account holds it.

        Args:
            tool_id (str): The id of the story.
            account (ToolAccount): The account to assign.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolClaimedError: If another account holds the story.
        """
        story = await self._fetch("assign", tool_id)
        owners = self._array("assign", story.get("owner_ids"))
        if account.id in owners:
            self.logger.debug("Story %s is held by %s already.", tool_id, account.id)
            return await self._item("assign", tool_id)
        if owners:
            holder = (await self._item("assign", tool_id)).assignee
            holder_name = holder.display_name if holder is not None else "another member"
            self._fail(
                SEProjectToolClaimedError,
                "assign",
                f"The story {tool_id} is held by {holder_name} ({owners[0]}).",
                "Ask the holder to release it.",
            )
        await self.client.request("assign", "PUT", self._story_path("assign", tool_id), {"owner_ids": [account.id]})
        self.logger.info("Assigned story %s to %s.", tool_id, account.id)
        return await self._item("assign", tool_id)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the owners of one story.

        Args:
            tool_id (str): The id of the story.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        owners: List[JsonValue] = []
        await self.client.request("unassign", "PUT", self._story_path("unassign", tool_id), {"owner_ids": owners})
        self.logger.info("Unassigned story %s.", tool_id)
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the active member of a handle, by mention name, email or the local part of the email.

        Args:
            handle (str): The handle.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when there is none.
        """
        wanted = handle.strip().lower()
        for member in await self._members("find_account"):
            profile = self._object("find_account", member.get("profile"))
            if member.get("disabled") is True or profile.get("deactivated") is True:
                continue
            email = self._text(profile, "email_address").lower()
            candidates = (self._text(profile, "mention_name").lower(), email, email.split("@")[0])
            if wanted in candidates:
                self.logger.debug("Found the member of handle %s.", handle)
                return ToolAccount(id=self._text(member, "id"), display_name=self._text(profile, "name"), handle=handle)
        self.logger.warning("No active Shortcut member has the handle %s.", handle)
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one story.

        Args:
            tool_id (str): The id of the story.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: Always ``None``.
        """
        names = self._label_names(await self._fetch("remove_label", tool_id))
        if label not in names:
            self.logger.debug("Story %s has no label %s.", tool_id, label)
            return None
        kept = [name for name in names if name != label]
        await self.client.request(
            "remove_label", "PUT", self._story_path("remove_label", tool_id), {"labels": self._refs(kept)}
        )
        self.logger.info("Removed the label %s from story %s.", label, tool_id)
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one story for an issue, where one fingerprint gives one story.

        Args:
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint that makes the filing idempotent.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one for a known fingerprint.
        """
        marker = self.FINGERPRINT_MARKER.format(fingerprint=fingerprint)
        for story in await self._search("file_issue", True):
            if marker in self._text(story, "description").splitlines():
                self.logger.info("Found the story of fingerprint %s.", fingerprint)
                return FiledIssue(
                    tool_id=str(story.get("id")), url=self._text(story, "app_url"), fingerprint=fingerprint, kind=kind
                )
        match kind:
            case FiledIssueKind.BUG:
                story_type = self.BUG_TYPE
            case _:
                story_type = self.ISSUE_TYPE
        payload = await self._story_body("file_issue", title, body + "\n\n" + marker, labels, story_type)
        created = self._object("file_issue", await self.client.request("file_issue", "POST", "/stories", payload))
        self.logger.info("Filed the story of fingerprint %s.", fingerprint)
        return FiledIssue(
            tool_id=str(created.get("id")), url=self._text(created, "app_url"), fingerprint=fingerprint, kind=kind
        )
