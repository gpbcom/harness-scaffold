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
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class ShortcutStoryReader:
    """Read a Shortcut story as a ``BoardItem``.

    Attributes:
        ROADMAP_ID_PATTERN (ClassVar[str]): The pattern of the roadmap ID that opens a story name.
        mapping (Optional[ColumnMapping]): The columns of the ticket states.
        logger (Logger): Logger of the reader.

    Notes:
        - It is pure: it makes no call and reads no file.
    """

    ROADMAP_ID_PATTERN: ClassVar[str] = r"^(P\d+|E\d+\.\d+|T\d+\.\d+)(?=[\s:]|$)"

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

    def _items(self, value: JsonValue) -> List[JsonValue]:
        """Return a value as a list, empty when it is not one.

        Args:
            value (JsonValue): The raw value.

        Returns:
            List[JsonValue]: The list, or an empty one.
        """
        return value if isinstance(value, list) else []

    def _column(self, story: Dict[str, JsonValue], states: Dict[int, str]) -> Optional[str]:
        """Return the name of the workflow state of a story, when known.

        Args:
            story (Dict[str, JsonValue]): The story.
            states (Dict[int, str]): The names of the workflow states by id.

        Returns:
            Optional[str]: The state name, or ``None``.
        """
        state_id = story.get("workflow_state_id")
        if isinstance(state_id, int) and not isinstance(state_id, bool):
            return states.get(state_id)
        self.logger.debug("A Shortcut story has no workflow state id.")
        return None

    def _assignee(self, story: Dict[str, JsonValue], members: Dict[str, str]) -> Optional[ToolAccount]:
        """Return the first owner of a story as an account.

        Args:
            story (Dict[str, JsonValue]): The story.
            members (Dict[str, str]): The profile names by member id.

        Returns:
            Optional[ToolAccount]: The account, or ``None`` without a usable owner.
        """
        owners = self._items(story.get("owner_ids"))
        if owners and isinstance(owners[0], str) and owners[0]:
            return ToolAccount(id=owners[0], display_name=members.get(owners[0], owners[0]))
        self.logger.debug("A Shortcut story has no usable owner.")
        return None

    def _parent(self, story: Dict[str, JsonValue], epics: Dict[int, str]) -> Optional[str]:
        """Return the roadmap ID of the epic of a story.

        Args:
            story (Dict[str, JsonValue]): The story.
            epics (Dict[int, str]): The epic names by id.

        Returns:
            Optional[str]: The roadmap ID, or ``None``.
        """
        epic_id = story.get("epic_id")
        if isinstance(epic_id, int) and not isinstance(epic_id, bool) and epic_id in epics:
            return self.roadmap_id(epics[epic_id])
        self.logger.debug("A Shortcut story has no known epic.")
        return None

    def _blocked_by(self, story: Dict[str, JsonValue], stories: Dict[int, str]) -> List[str]:
        """Return the roadmap IDs of the stories that block a story, in link order.

        Args:
            story (Dict[str, JsonValue]): The story.
            stories (Dict[int, str]): The story names by id.

        Returns:
            List[str]: The roadmap IDs.
        """
        blocked_by: List[str] = []
        for link in self._items(story.get("story_links")):
            if not isinstance(link, dict) or link.get("verb") != "blocks" or link.get("type") != "object":
                continue
            subject_id = link.get("subject_id")
            if not isinstance(subject_id, int) or isinstance(subject_id, bool) or subject_id not in stories:
                continue
            roadmap_id = self.roadmap_id(stories[subject_id])
            if roadmap_id:
                blocked_by.append(roadmap_id)
        self.logger.debug("Found %d blocking stories.", len(blocked_by))
        return blocked_by

    def _labels(self, story: Dict[str, JsonValue]) -> List[str]:
        """Return the names of the labels of a story.

        Args:
            story (Dict[str, JsonValue]): The story.

        Returns:
            List[str]: The label names.
        """
        names: List[str] = []
        for label in self._items(story.get("labels")):
            if isinstance(label, dict) and isinstance(label.get("name"), str) and label["name"]:
                names.append(str(label["name"]))
        self.logger.debug("Found %d labels.", len(names))
        return names

    ############################
    # Publicly Exposed Methods #
    ############################

    def roadmap_id(self, title: str) -> Optional[str]:
        """Return the roadmap ID that opens a title.

        Args:
            title (str): The title or name.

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

    def read(
        self,
        story: Dict[str, JsonValue],
        states: Dict[int, str],
        members: Dict[str, str],
        epics: Dict[int, str],
        stories: Dict[int, str],
    ) -> Optional[BoardItem]:
        """Read one story as a board item.

        Args:
            story (Dict[str, JsonValue]): The story.
            states (Dict[int, str]): The names of the workflow states by id.
            members (Dict[str, str]): The profile names by member id.
            epics (Dict[int, str]): The epic names by id.
            stories (Dict[int, str]): The story names by id.

        Returns:
            Optional[BoardItem]: The item, or ``None`` when the story has no id, no name or no roadmap ID.
        """
        story_id = story.get("id")
        name = story.get("name")
        if not isinstance(story_id, int) or isinstance(story_id, bool) or not isinstance(name, str):
            self.logger.warning("Skipped a Shortcut story without an int id or a str name.")
            return None
        roadmap_id = self.roadmap_id(name)
        if roadmap_id is None:
            self.logger.debug("Skipped Shortcut story %d: its name opens with no roadmap ID.", story_id)
            return None
        state = self._column(story, states)
        url = story.get("app_url")
        item = BoardItem(
            roadmap_id=roadmap_id,
            kind=self.kind_of(roadmap_id),
            title=name,
            tool_id=str(story_id),
            url=url if isinstance(url, str) and url.strip() else None,
            parent=self._parent(story, epics),
            blocked_by=self._blocked_by(story, stories),
            column=self.mapping.state_of(state) if self.mapping is not None and state is not None else None,
            closed=bool(story.get("completed")),
            assignee=self._assignee(story, members),
            milestone=None,
            pull_request=None,
            labels=self._labels(story),
        )
        self.logger.debug("Read Shortcut story %d as %s.", story_id, roadmap_id)
        return item
