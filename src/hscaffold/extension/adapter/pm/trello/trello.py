from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.reader.reader import TrelloReader
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.description.description import ToolDescription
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
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.adapter.pm.tool.column.column import ToolColumn
from hscaffold.model.extension.adapter.pm.tool.label.label import ToolLabel


class TrelloAdapter(ProjectToolAdapter):
    """The Trello project-management adapter (REQ-T04-09), one card per phase, epic and ticket.

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``trello``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What Trello does natively.
        NEEDED (ClassVar[Tuple[str, ...]]): The permissions the adapter needs.
        NO_BOARD (ClassVar[str]): The reason of every degradation when no board is set.
        NO_BOARD_INSTEAD (ClassVar[str]): What the person can do when no board is set.
        CARD_FIELDS (ClassVar[str]): The fields read of a card.
        ROADMAP_ID (ClassVar[re.Pattern[str]]): A roadmap ID at the start of a name, ended by a space, a colon or
            the end of the text.
        api (TrelloApi): The client that sends the calls.
        reader (TrelloReader): The reader of the board and of its cards' descriptions, its name empty when
            ``project-management.project`` is.
        project (Optional[ProjectManagementConfig]): The project-management section of the configuration.
        mapping (Optional[ColumnMapping]): The columns of the ticket states.
        logger (Logger): Logger of the adapter.

    Notes:
        - **No call and no credential read happens in the constructor, nor when no board is set.**
        - Trello has no parent, blocked-by or milestone: they are written in the card's description, or degraded.
    """

    ID: ClassVar[str] = "trello"
    DISPLAY_NAME: ClassVar[str] = "Trello"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {PmCapability.ASSIGNEES, PmCapability.LABELS, PmCapability.TRANSITIONS}
    )
    NEEDED: ClassVar[Tuple[str, ...]] = ("read", "write")
    NO_BOARD: ClassVar[str] = "No Trello board is set: project-management.project is empty."
    NO_BOARD_INSTEAD: ClassVar[str] = "Set project-management.project to the name of the Trello board."
    CARD_FIELDS: ClassVar[str] = "name,desc,idList,closed,dueComplete,idMembers,idLabels,url"
    ROADMAP_ID: ClassVar[re.Pattern[str]] = re.compile(r"^[A-Z]+[0-9]+(?:\.[0-9]+)*(?=[\s:]|$)")

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        api: Optional[TrelloApi] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter, with no call and no credential read.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            api (Optional[TrelloApi]): The client to use, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.api = api if api else TrelloApi()
        self.reader = TrelloReader(self.api, project.project if project and project.project else "")
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _no_board(self, operation: str) -> Degradation:
        """Report that no board is set.

        Args:
            operation (str): The operation that degrades.

        Returns:
            Degradation: The degradation saying no board is set.
        """
        return self._degrade(operation, self.NO_BOARD, self.NO_BOARD_INSTEAD)

    def _text(self, entry: JsonValue, key: str) -> str:
        """Read one string field of a JSON object.

        Args:
            entry (JsonValue): The JSON value, an object when well formed.
            key (str): The field to read.

        Returns:
            str: The field, empty when it is absent or not a string.
        """
        return str(entry[key]) if isinstance(entry, dict) and isinstance(entry.get(key), str) else ""

    def _texts(self, entry: JsonValue, key: str) -> List[str]:
        """Read one list-of-strings field of a JSON object.

        Args:
            entry (JsonValue): The JSON value, an object when well formed.
            key (str): The field to read.

        Returns:
            List[str]: The strings, empty when the field is absent or not a list.
        """
        values = entry.get(key) if isinstance(entry, dict) else None
        self.logger.debug("Read the list field %s.", key)
        return [item for item in values if isinstance(item, str)] if isinstance(values, list) else []

    def _first_word(self, text: str) -> str:
        """Return the first word of a text.

        Args:
            text (str): The text.

        Returns:
            str: Its first word, empty when it has none.
        """
        return (text.split() or [""])[0]

    def _id_of(self, name: str) -> str:
        """Read the roadmap ID a card name starts with.

        Args:
            name (str): The name of a card, or a title.

        Returns:
            str: The roadmap ID, empty when the name starts with none.
        """
        found = self.ROADMAP_ID.match(name.strip())
        self.logger.debug("The name holds %s roadmap ID.", "a" if found else "no")
        return found.group(0) if found else ""

    def _kind_of(self, desc: str) -> BoardItemKind:
        """Read the kind of item written in a description.

        Args:
            desc (str): The card's description.

        Returns:
            BoardItemKind: The kind written, a ticket when there is none or it is unknown.
        """
        values = self.reader.values_of(desc, TrelloReader.KIND_KEY)
        try:
            return BoardItemKind(values[0]) if values else BoardItemKind.TICKET
        except ValueError:
            self.logger.warning("A card holds the unknown kind %s: it is read as a ticket.", values[0])
            return BoardItemKind.TICKET

    def _item(self, card: JsonValue, context: Tuple[List[ToolColumn], List[ToolAccount], List[ToolLabel]]) -> BoardItem:
        """Turn a card into a board item.

        Args:
            card (JsonValue): The card as Trello answers it.
            context (Tuple[List[ToolColumn], List[ToolAccount], List[ToolLabel]]): The lists, members and labels.

        Returns:
            BoardItem: The item.
        """
        lists, members, labels = context
        name = self._text(card, "name")
        desc = self._text(card, "desc")
        parents = self.reader.values_of(desc, TrelloReader.PARENT_KEY)
        blockers = self.reader.values_of(desc, TrelloReader.BLOCKED_BY_KEY)
        list_names = {column.id: column.name for column in lists}
        state = self.mapping.state_of(list_names.get(self._text(card, "idList"), "")) if self.mapping else None
        owners = self._texts(card, "idMembers")
        assignee: Optional[ToolAccount] = None
        if owners:
            known = [member for member in members if member.id == owners[0]]
            assignee = ToolAccount(id=owners[0], display_name=known[0].display_name if known else owners[0])
        card_labels = set(self._texts(card, "idLabels"))
        closed = card.get("closed") is True or card.get("dueComplete") is True if isinstance(card, dict) else False
        roadmap_id = self._id_of(name) or self._first_word(name)
        self.logger.debug("Read card %s.", roadmap_id)
        return BoardItem(
            roadmap_id=roadmap_id,
            kind=self._kind_of(desc),
            title=name,
            tool_id=self._text(card, "id"),
            url=self._text(card, "url") or None,
            parent=self._first_word(parents[0]) if parents else None,
            blocked_by=[self._first_word(value) for value in blockers],
            column=state,
            closed=closed,
            assignee=assignee,
            labels=[label.name for label in labels if label.id in card_labels],
        )

    def _title_of(self, roadmap_id: str, title: str) -> str:
        """Prefix a title with its roadmap id unless it starts with it, whole.

        Args:
            roadmap_id (str): The roadmap id.
            title (str): The title.

        Returns:
            str: The title of the card.
        """
        if not roadmap_id or self._id_of(title) == roadmap_id:
            self.logger.debug("The title is kept as it is.")
            return title
        return f"{roadmap_id} {title}"

    async def _context(self, operation: str) -> Tuple[List[ToolColumn], List[ToolAccount], List[ToolLabel]]:
        """Read what a card's ids are looked up in.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            Tuple[List[ToolColumn], List[ToolAccount], List[ToolLabel]]: The open lists, the members and the labels.
        """
        lists = await self.reader.lists(operation)
        members = await self.reader.members(operation)
        labels = await self.reader.labels(operation)
        self.logger.debug("Read the context of %s.", operation)
        return lists, members, labels

    async def _cards(self, operation: str) -> List[JsonValue]:
        """Read every card of the board.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[JsonValue]: The cards.
        """
        board_id = await self.reader.require_board(operation)
        answer = await self.api.request(
            "GET", f"/boards/{board_id}/cards/all", operation, params={"fields": self.CARD_FIELDS}
        )
        cards = list(answer) if isinstance(answer, list) else []
        self.logger.debug("Read %d cards of the board.", len(cards))
        return cards

    async def _plain_cards(self, operation: str) -> List[JsonValue]:
        """Read the cards of the board that are not filed issues.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            List[JsonValue]: The cards with no fingerprint.
        """
        return [
            card
            for card in await self._cards(operation)
            if not self.reader.values_of(self._text(card, "desc"), TrelloReader.FINGERPRINT_KEY)
        ]

    async def _card(self, tool_id: str, operation: str) -> JsonValue:
        """Read one card.

        Args:
            tool_id (str): The id of the card.
            operation (str): The operation, for the errors and the logs.

        Returns:
            JsonValue: The card.
        """
        return await self.api.request("GET", f"/cards/{tool_id}", operation, params={"fields": self.CARD_FIELDS})

    async def _read(self, tool_id: str, operation: str) -> BoardItem:
        """Read one card as an item.

        Args:
            tool_id (str): The id of the card.
            operation (str): The operation, for the errors and the logs.

        Returns:
            BoardItem: The item.
        """
        return self._item(await self._card(tool_id, operation), await self._context(operation))

    async def _list_id(self, state: TicketState, operation: str) -> str:
        """Find the open list of a state, which is never created.

        Args:
            state (TicketState): The state.
            operation (str): The operation, for the errors and the logs.

        Returns:
            str: The id of the list.

        Raises:
            SEProjectToolColumnError: When there is no mapping, or its list is missing.
        """
        if self.mapping is None:
            self.logger.error("No column mapping is set")
            raise SEProjectToolColumnError(
                self.ID,
                operation,
                "No column mapping is set",
                "Set project-management.columns in harness.yaml",
            )
        lists = {entry.name: entry.id for entry in await self.reader.lists(operation)}
        column = self.mapping.column_for(state)
        if column not in lists:
            self.logger.error("The list %s of the state %s is not an open list of the board", column, state.value)
            raise SEProjectToolColumnError(
                self.ID,
                operation,
                f"The list {column} of the state {state.value} is not an open list of the board",
                f"Create the list {column} on the board, or change its mapping",
            )
        self.logger.debug("The state %s is the list %s.", state.value, column)
        return lists[column]

    async def _create_list(self, operation: str) -> str:
        """Find the list new cards go to.

        Args:
            operation (str): The operation, for the errors and the logs.

        Returns:
            str: The id of the list.

        Raises:
            SEProjectToolColumnError: When the board has no list for the backlog.
        """
        if self.mapping is not None:
            return await self._list_id(TicketState.BACKLOG, operation)
        lists = await self.reader.lists(operation)
        if not lists:
            self.logger.error("The board has no open list")
            raise SEProjectToolColumnError(
                self.ID,
                operation,
                "The board has no open list",
                "Create the lists of the board",
            )
        self.logger.debug("No mapping: cards go to the first list.")
        return lists[0].id

    async def _put(self, tool_id: str, params: Dict[str, str], operation: str) -> JsonValue:
        """Update one card.

        Args:
            tool_id (str): The id of the card.
            params (Dict[str, str]): The fields to write.
            operation (str): The operation, for the errors and the logs.

        Returns:
            JsonValue: Trello's answer.
        """
        return await self.api.request("PUT", f"/cards/{tool_id}", operation, params=params)

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> ToolDescription:
        """Describe the adapter, with no capability when no board is set.

        Returns:
            ToolDescription: Its id, interface version and capabilities.
        """
        if not self.reader.name:
            self.logger.debug("No board is set: no capability.")
            return ToolDescription(tool_id=self.ID, interface_version=self.INTERFACE_VERSION, capabilities=[])
        return super().describe()

    def board_url(self) -> Optional[str]:
        """Give the address of the board, as an earlier operation found it, with no call.

        Returns:
            Optional[str]: The address, ``None`` when no board is set or none was found yet.

        Notes:
            - ``ensure_project``, and every operation that reads the board, finds it and keeps its address.
        """
        if not self.reader.name:
            self._no_board("board_url")
            return None
        self.logger.debug("The board has %s address.", "an" if self.reader.url else "no")
        return self.reader.url

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Read the account in use and the permissions of its token.

        Returns:
            Union[AccessCheck, Degradation]: The account, the rights granted and the rights needed.
        """
        if not self.reader.name:
            return self._no_board("check_access")
        me = await self.api.request("GET", "/members/me", "check_access", params={"fields": "fullName,username"})
        account = ToolAccount(
            id=self._text(me, "id"),
            display_name=self._text(me, "fullName") or self._text(me, "username"),
            handle=self._text(me, "username") or None,
        )
        granted = await self.api.permissions("check_access")
        self.logger.info("Checked the Trello access of %s.", account.display_name)
        return AccessCheck(account=account, granted=granted, needed=list(self.NEEDED))

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the board, or create it with no list.

        Returns:
            Union[ProjectBoard, Degradation]: The board.
        """
        if not self.reader.name:
            return self._no_board("ensure_project")
        found = await self.reader.ensure_board("ensure_project")
        self.logger.info("Ensured the Trello board %s.", found.name)
        return found

    async def columns(self) -> Union[List[str], Degradation]:
        """List the open lists of the board.

        Returns:
            Union[List[str], Degradation]: The names of the lists, in board order.
        """
        if not self.reader.name:
            return self._no_board("columns")
        names = [entry.name for entry in await self.reader.lists("columns")]
        self.logger.debug("The board has %d open lists.", len(names))
        return names

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose list is not an open list.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose list is missing, in the order of the states.
        """
        if not self.reader.name:
            self._no_board("check_columns")
            return []
        lists = {entry.name for entry in await self.reader.lists("check_columns")}
        missing = [state for state in ColumnMapping.STATES if mapping.column_for(state) not in lists]
        for state in missing:
            self.logger.warning("The state %s has no list %s.", state.value, mapping.column_for(state))
        self.logger.debug("Checked the lists: %d missing.", len(missing))
        return missing

    async def create_item(
        self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]
    ) -> Union[BoardItem, Degradation]:
        """Create one card, unless one whose title starts with the roadmap id exists.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap id.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            milestone (Optional[str]): The milestone, carried as a label.

        Returns:
            Union[BoardItem, Degradation]: The card, the existing one when there is one.
        """
        if not self.reader.name:
            return self._no_board("create_item")
        context = await self._context("create_item")
        for card in await self._plain_cards("create_item"):
            if self._id_of(self._text(card, "name")) == roadmap_id:
                self.logger.info("The card %s exists already.", roadmap_id)
                return self._item(card, context)
        list_id = await self._create_list("create_item")
        params = {
            "idList": list_id,
            "name": self._title_of(roadmap_id, title),
            "desc": self.reader.with_values(body, TrelloReader.KIND_KEY, [kind.value]),
        }
        label_ids = await self.reader.label_ids(labels + ([milestone] if milestone else []), "create_item")
        if label_ids:
            params["idLabels"] = ",".join(label_ids)
        created = await self.api.request("POST", "/cards", "create_item", params=params)
        context = await self._context("create_item")
        self.logger.info("Created the card %s.", roadmap_id)
        return self._item(created, context)

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Update one card, keeping its block, its members and the labels a person added.

        Args:
            tool_id (str): The id of the card.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.

        Returns:
            Union[BoardItem, Degradation]: The card.
        """
        if not self.reader.name:
            return self._no_board("update_item")
        card = await self._card(tool_id, "update_item")
        roadmap_id = self._id_of(self._text(card, "name"))
        label_ids = self._texts(card, "idLabels")
        for label_id in await self.reader.label_ids(labels, "update_item"):
            if label_id not in label_ids:
                label_ids.append(label_id)
        await self._put(
            tool_id,
            {
                "name": self._title_of(roadmap_id, title),
                "desc": self.reader.with_body(self._text(card, "desc"), body),
                "idLabels": ",".join(label_ids),
            },
            "update_item",
        )
        self.logger.info("Updated the card %s.", roadmap_id)
        return await self._read(tool_id, "update_item")

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one card.

        Args:
            tool_id (str): The id of the card.

        Returns:
            Union[BoardItem, Degradation]: The card.
        """
        if not self.reader.name:
            return self._no_board("read_item")
        item = await self._read(tool_id, "read_item")
        self.logger.debug("Read the card %s.", item.roadmap_id)
        return item

    async def list_items(self) -> List[BoardItem]:
        """List the cards of the board, filed issues and cards with no roadmap ID left out.

        Returns:
            List[BoardItem]: The cards.
        """
        if not self.reader.name:
            self._no_board("list_items")
            return []
        context = await self._context("list_items")
        cards = await self._plain_cards("list_items")
        items = [self._item(card, context) for card in cards if self._id_of(self._text(card, "name"))]
        self.logger.debug("Left out %d cards that hold no roadmap ID.", len(cards) - len(items))
        self.logger.info("Listed %d cards.", len(items))
        return items

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Write a link in the card's description and attach it, as Trello has no such link.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The id of the card the link starts from.
            to_id (str): The id of the card the link points to.

        Returns:
            Union[ItemLink, Degradation]: The degradation naming the closest link.
        """
        if not self.reader.name:
            return self._no_board("link")
        target = await self._card(to_id, "link")
        url = self._text(target, "url")
        target_name = self._text(target, "name")
        line = f"{self._id_of(target_name) or self._first_word(target_name)} {url}"
        source = await self._card(from_id, "link")
        desc = self._text(source, "desc")
        key = TrelloReader.PARENT_KEY if kind == LinkKind.PARENT else TrelloReader.BLOCKED_BY_KEY
        known = self.reader.values_of(desc, key)
        values = [line] if kind == LinkKind.PARENT else known + ([] if line in known else [line])
        if values != known:
            await self._put(from_id, {"desc": self.reader.with_values(desc, key, values)}, "link")
        attached = await self.api.request("GET", f"/cards/{from_id}/attachments", "link", params={"fields": "url"})
        urls = [self._text(entry, "url") for entry in attached] if isinstance(attached, list) else []
        if url not in urls:
            await self.api.request(
                "POST", f"/cards/{from_id}/attachments", "link", params={"url": url, "name": kind.value}
            )
        self.logger.info("Linked the card %s to %s in its description.", from_id, to_id)
        label = "parent" if kind == LinkKind.PARENT else "blocked-by"
        return self._degrade(
            "link",
            f"Trello has no {label} link.",
            "The link is written in the card's description and attached to the card as a card link.",
        )

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move one card to the list of a state.

        Args:
            tool_id (str): The id of the card.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The card.

        Raises:
            SEProjectToolTransitionError: When Trello refuses the move.
        """
        if not self.reader.name:
            return self._no_board("move_item")
        list_id = await self._list_id(state, "move_item")
        lists = await self.reader.lists("move_item")
        card = await self._card(tool_id, "move_item")
        current = {entry.id: entry.name for entry in lists}.get(self._text(card, "idList"), "an unknown list")
        target = self.mapping.column_for(state) if self.mapping else ""
        try:
            await self.api.request(
                "PUT",
                f"/cards/{tool_id}",
                "move_item",
                params={"idList": list_id},
                refusal=SEProjectToolTransitionError,
            )
        except SEProjectToolTransitionError as error:
            self.logger.error("Trello refused to move the card from %s to %s", current, target)
            raise SEProjectToolTransitionError(
                self.ID,
                "move_item",
                f"Trello refused to move the card from {current} to {target}",
                "Check the rules of the board",
            ) from error
        self.logger.info("Moved the card %s to %s.", tool_id, target)
        return await self._read(tool_id, "move_item")

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Mark one card complete, keeping it in its list with its members.

        Args:
            tool_id (str): The id of the card.

        Returns:
            Union[BoardItem, Degradation]: The card.
        """
        if not self.reader.name:
            return self._no_board("close_item")
        await self._put(tool_id, {"dueComplete": "true"}, "close_item")
        self.logger.info("Closed the card %s.", tool_id)
        return await self._read(tool_id, "close_item")

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Report that Trello has no milestones.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: The degradation.
        """
        if not self.reader.name:
            return self._no_board("ensure_milestone")
        self.logger.debug("The milestone %s is a label: Trello has no milestones.", name)
        return self._degrade(
            "ensure_milestone",
            "Trello has no milestones.",
            "The phase is a card of its own, and its tickets carry its label.",
        )

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Report that Trello has no milestones.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: The degradation.
        """
        if not self.reader.name:
            return self._no_board("close_milestone")
        self.logger.debug("The milestone %s is a label: Trello has no milestones.", name)
        return self._degrade(
            "close_milestone",
            "Trello has no milestones.",
            "The phase is a card of its own, and its tickets carry its label.",
        )

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels the board lacks, once.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when no board is set.
        """
        if not self.reader.name:
            return self._no_board("ensure_labels")
        await self.reader.label_ids(labels, "ensure_labels")
        self.logger.info("Ensured %d labels.", len(labels))
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign one card to an account, refusing a card another member holds.

        Args:
            tool_id (str): The id of the card.
            account (ToolAccount): The account to assign.

        Returns:
            Union[BoardItem, Degradation]: The card.

        Raises:
            SEProjectToolClaimedError: When another member holds the card.
            SEProjectToolRefusedError: When Trello refuses the assignment.
        """
        if not self.reader.name:
            return self._no_board("assign")
        card = await self._card(tool_id, "assign")
        owners = self._texts(card, "idMembers")
        others = [owner for owner in owners if owner != account.id]
        if others:
            names = {member.id: member.display_name for member in await self.reader.members("assign")}
            self.logger.error("The card is held by %s (%s)", names.get(others[0], others[0]), others[0])
            raise SEProjectToolClaimedError(
                self.ID,
                "assign",
                f"The card is held by {names.get(others[0], others[0])} ({others[0]})",
                "Ask its holder to release it",
            )
        if account.id not in owners:
            await self.api.request(
                "POST",
                f"/cards/{tool_id}/idMembers",
                "assign",
                params={"value": account.id},
                refusal=SEProjectToolRefusedError,
            )
            self.logger.info("Assigned the card %s.", tool_id)
        else:
            self.logger.debug("The card %s is held by the account already.", tool_id)
            return self._item(card, await self._context("assign"))
        return await self._read(tool_id, "assign")

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove every member of one card.

        Args:
            tool_id (str): The id of the card.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when no board is set.
        """
        if not self.reader.name:
            return self._no_board("unassign")
        for owner in self._texts(await self._card(tool_id, "unassign"), "idMembers"):
            await self.api.request("DELETE", f"/cards/{tool_id}/idMembers/{owner}", "unassign")
        self.logger.info("Unassigned the card %s.", tool_id)
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the board member whose username is the handle.

        Args:
            handle (str): The handle of the account.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when there is none.
        """
        if not self.reader.name:
            self._no_board("find_account")
            return None
        for member in await self.reader.members("find_account"):
            if member.handle == handle:
                self.logger.info("Found the account of %s.", handle)
                return ToolAccount(id=member.id, display_name=member.display_name, handle=handle)
        self.logger.warning("No board member has the handle %s.", handle)
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one card, when it carries it.

        Args:
            tool_id (str): The id of the card.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when no board is set.
        """
        if not self.reader.name:
            return self._no_board("remove_label")
        label_id = {entry.name: entry.id for entry in await self.reader.labels("remove_label")}.get(label)
        if label_id and label_id in self._texts(await self._card(tool_id, "remove_label"), "idLabels"):
            await self.api.request("DELETE", f"/cards/{tool_id}/idLabels/{label_id}", "remove_label")
            self.logger.info("Removed the label %s from the card %s.", label, tool_id)
        else:
            self.logger.debug("The card %s carries no label %s.", tool_id, label)
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one issue as a card, where one fingerprint gives one card.

        Args:
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint that makes the filing idempotent.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one for a known fingerprint.
        """
        if not self.reader.name:
            return self._no_board("file_issue")
        for card in await self._cards("file_issue"):
            if fingerprint in self.reader.values_of(self._text(card, "desc"), TrelloReader.FINGERPRINT_KEY):
                self.logger.info("The issue is filed already.")
                return FiledIssue(
                    tool_id=self._text(card, "id"),
                    url=self._text(card, "url") or None,
                    fingerprint=fingerprint,
                    kind=kind,
                )
        list_id = await self._create_list("file_issue")
        desc = self.reader.with_values(body, TrelloReader.FINGERPRINT_KEY, [fingerprint])
        params = {
            "idList": list_id,
            "name": title,
            "desc": self.reader.with_values(desc, TrelloReader.ISSUE_KIND_KEY, [kind.value]),
        }
        label_ids = await self.reader.label_ids(labels, "file_issue")
        if label_ids:
            params["idLabels"] = ",".join(label_ids)
        created = await self.api.request("POST", "/cards", "file_issue", params=params)
        self.logger.info("Filed the issue as a card.")
        return FiledIssue(
            tool_id=self._text(created, "id"),
            url=self._text(created, "url") or None,
            fingerprint=fingerprint,
            kind=kind,
        )
