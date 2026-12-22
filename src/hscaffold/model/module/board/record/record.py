from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.exception import (
    SEBoardRecordBlockedByMismatch,
    SEBoardRecordInvalidBlockedBy,
    SEBoardRecordInvalidKind,
    SEBoardRecordInvalidMilestone,
    SEBoardRecordInvalidParent,
    SEBoardRecordInvalidRoadmapId,
    SEBoardRecordInvalidTitle,
    SEBoardRecordInvalidToolId,
    SEBoardRecordInvalidUrl,
    SEBoardRecordKindMismatch,
    SEBoardRecordParentMismatch,
)


class BoardRecord(BaseModel):
    """The tracked record of one board item (E-F6-01, BR-F6-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case aliases and field names.
        ROADMAP_ID_PATTERN (ClassVar[str]): The shape of a phase, epic or ticket id.
        TICKET_ID_PATTERN (ClassVar[str]): The shape of a ticket id.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        KIND_PREFIXES (ClassVar[Dict[str, BoardItemKind]]): The kind each roadmap id prefix stands for.
        PARENT_PREFIXES (ClassVar[Dict[BoardItemKind, str]]): The prefix of the parent each kind needs.
        roadmap_id (str): The roadmap id of the item.
        kind (BoardItemKind): The kind of the item.
        title (str): The title of the item.
        tool_id (Optional[str]): The id of the item in the board tool.
        url (Optional[str]): The address of the item in the board tool.
        parent (Optional[str]): The roadmap id of the parent item.
        blocked_by (List[str]): The ticket ids that block the item.
        milestone (Optional[str]): The milestone of the item.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    ROADMAP_ID_PATTERN: ClassVar[str] = r"^(P\d+|E\d+\.\d+|T\d+\.\d{2})$"
    TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "kind": "kind", "title": "title"}
    KIND_PREFIXES: ClassVar[Dict[str, BoardItemKind]] = {
        "P": BoardItemKind.PHASE,
        "E": BoardItemKind.EPIC,
        "T": BoardItemKind.TICKET,
    }
    PARENT_PREFIXES: ClassVar[Dict[BoardItemKind, str]] = {BoardItemKind.EPIC: "P", BoardItemKind.TICKET: "E"}

    roadmap_id: str = Field(description="The roadmap id of the item: P, E or T followed by its number.")
    kind: BoardItemKind = Field(description="The kind of the item.")
    title: str = Field(description="The title of the item.")
    tool_id: Optional[str] = Field(default=None, description="The id of the item in the board tool.")
    url: Optional[str] = Field(default=None, description="The address of the item in the board tool.")
    parent: Optional[str] = Field(default=None, description="The roadmap id of the parent item.")
    blocked_by: List[str] = Field(default=[], description="The ticket ids that block the item.")
    milestone: Optional[str] = Field(default=None, description="The milestone of the item.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        missing = {name: None for name, alias in cls.REQUIRED.items() if name not in data and alias not in data}
        return {**missing, **data}

    @field_validator("roadmap_id", mode="before")
    def validate_roadmap_id(cls, value: JsonValue) -> str:
        """Check that ``roadmap_id`` is a phase, epic or ticket id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEBoardRecordInvalidRoadmapId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ROADMAP_ID_PATTERN, text):
            raise SEBoardRecordInvalidRoadmapId(
                f"Invalid roadmap_id: {value!r}.", "Must be a phase, epic or ticket id such as P6, E6.1 or T6.01."
            )
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> BoardItemKind:
        """Check that ``kind`` is a ``BoardItemKind`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BoardItemKind: The kind.

        Raises:
            SEBoardRecordInvalidKind: If the value is neither a ``BoardItemKind`` nor one of its values.
        """
        if isinstance(value, BoardItemKind):
            return value
        if isinstance(value, str) and value in {member.value for member in BoardItemKind}:
            return BoardItemKind(value)
        raise SEBoardRecordInvalidKind(
            f"Invalid kind: {value!r}.", f"Must be one of: {', '.join(member.value for member in BoardItemKind)}."
        )

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SEBoardRecordInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardRecordInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("tool_id", mode="before")
    def validate_tool_id(cls, value: JsonValue) -> Optional[str]:
        """Check that ``tool_id`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped id, or ``None``.

        Raises:
            SEBoardRecordInvalidToolId: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardRecordInvalidToolId(f"Invalid tool_id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that ``url`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped address, or ``None``.

        Raises:
            SEBoardRecordInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardRecordInvalidUrl(f"Invalid url: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("parent", mode="before")
    def validate_parent(cls, value: JsonValue) -> Optional[str]:
        """Check that ``parent`` is ``None`` or a roadmap id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped id, or ``None``.

        Raises:
            SEBoardRecordInvalidParent: If the value is neither ``None`` nor a roadmap id.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ROADMAP_ID_PATTERN, text):
            raise SEBoardRecordInvalidParent(f"Invalid parent: {value!r}.", "Must be a phase, epic or ticket id.")
        return text

    @field_validator("blocked_by", mode="before")
    def validate_blocked_by(cls, value: JsonValue) -> List[str]:
        """Check that ``blocked_by`` is a list of ticket ids, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The ticket ids.

        Raises:
            SEBoardRecordInvalidBlockedBy: If the value is no list, or holds an item that is no ticket id.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and re.fullmatch(cls.TICKET_ID_PATTERN, item) for item in value
        ):
            raise SEBoardRecordInvalidBlockedBy(
                f"Invalid blocked_by: {value!r}.", "Must be a list of ticket ids such as T6.01."
            )
        return [item for item in value if isinstance(item, str)]

    @field_validator("milestone", mode="before")
    def validate_milestone(cls, value: JsonValue) -> Optional[str]:
        """Check that ``milestone`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped milestone, or ``None``.

        Raises:
            SEBoardRecordInvalidMilestone: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardRecordInvalidMilestone(f"Invalid milestone: {value!r}.", "Must be a non-empty string.")
        return text

    @model_validator(mode="after")
    def validate_consistency(self) -> BoardRecord:  # noqa: N804
        """Check that the kind, the parent and the blockers agree with the roadmap id.

        Returns:
            BoardRecord: The model.

        Raises:
            SEBoardRecordKindMismatch: If the kind does not match the prefix of the id.
            SEBoardRecordParentMismatch: If the parent is not of the kind above the item.
            SEBoardRecordBlockedByMismatch: If an item that is not a ticket has blockers.
        """
        if self.KIND_PREFIXES[self.roadmap_id[0]] != self.kind:
            raise SEBoardRecordKindMismatch(
                f"Invalid kind: {self.kind.value!r}.", f"Must match the prefix of {self.roadmap_id!r}."
            )
        expected = self.PARENT_PREFIXES.get(self.kind)
        if (expected is None and self.parent is not None) or (
            expected is not None and self.parent is not None and self.parent[0] != expected
        ):
            raise SEBoardRecordParentMismatch(
                f"Invalid parent: {self.parent!r}.", "Must be of the kind above the item, and none for a phase."
            )
        if self.blocked_by and self.kind != BoardItemKind.TICKET:
            raise SEBoardRecordBlockedByMismatch(
                f"Invalid blocked_by: {self.blocked_by!r}.", "Only a ticket can be blocked."
            )
        return self
