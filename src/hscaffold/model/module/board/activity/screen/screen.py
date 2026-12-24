from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.activity.person.person import ActivityPersonBlock
from hscaffold.model.module.board.activity.screen.exception import (
    SEActivityScreenDuplicatePerson,
    SEActivityScreenInvalidApprovals,
    SEActivityScreenInvalidDataAge,
    SEActivityScreenInvalidHostUnread,
    SEActivityScreenInvalidMayStart,
    SEActivityScreenInvalidPeople,
    SEActivityScreenInvalidProject,
    SEActivityScreenInvalidSource,
    SEActivityScreenInvalidTool,
    SEActivityScreenInvalidToolUnread,
    SEActivityScreenInvalidUnknown,
    SEActivityScreenInvalidWarnings,
)
from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine
from hscaffold.model.module.board.view.enums import BoardDataSource


class ActivityScreen(BaseModel):
    """Everything the team screen prints (S-F9-01, UC-F9-07).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        TICKET_ID_PATTERN (ClassVar[str]): The shape of a ticket id.
        DATA_AGE_S_MIN (ClassVar[int]): The lowest age of the data, in seconds.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        project (str): The name of the project.
        tool (Optional[str]): The configured project-management tool, ``None`` when there is no tool.
        source (BoardDataSource): Where the data comes from.
        data_age_s (Optional[int]): The age of the cached data, in whole seconds.
        tool_unread (bool): ``True`` when the tool could not be read.
        host_unread (bool): ``True`` when the Git host could not be read.
        people (List[ActivityPersonBlock]): The active people and their tickets.
        unknown (List[ActivityUnknownLine]): The claims held by no active person.
        approvals (List[ActivityApprovalLine]): The plans and pushes waiting for an approval.
        may_start (List[str]): The ids of the tickets that may start.
        warnings (List[str]): The warnings of the screen.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    DATA_AGE_S_MIN: ClassVar[int] = 0
    REQUIRED: ClassVar[Dict[str, str]] = {"project": "project"}

    project: str = Field(description="The name of the project.")
    tool: Optional[str] = Field(default=None, description="The configured project-management tool.")
    source: BoardDataSource = Field(default=BoardDataSource.FILES, description="Where the data comes from.")
    data_age_s: Optional[int] = Field(default=None, description="The age of the cached data, in whole seconds.")
    tool_unread: bool = Field(default=False, description="Whether the tool could not be read.")
    host_unread: bool = Field(default=False, description="Whether the Git host could not be read.")
    people: List[ActivityPersonBlock] = Field(default=[], description="The active people and their tickets.")
    unknown: List[ActivityUnknownLine] = Field(default=[], description="The claims held by no active person.")
    approvals: List[ActivityApprovalLine] = Field(default=[], description="The approvals that are waiting.")
    may_start: List[str] = Field(default=[], description="The ids of the tickets that may start.")
    warnings: List[str] = Field(default=[], description="The warnings of the screen.")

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

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> str:
        """Check that ``project`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEActivityScreenInvalidProject: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityScreenInvalidProject(f"Invalid project: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> Optional[str]:
        """Check that ``tool`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEActivityScreenInvalidTool: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityScreenInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> BoardDataSource:
        """Check that ``source`` is a ``BoardDataSource`` or its exact value, and give ``None`` the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BoardDataSource: The member.

        Raises:
            SEActivityScreenInvalidSource: If the value is neither a ``BoardDataSource`` nor one of its values.
        """
        if value is None:
            return BoardDataSource.FILES
        if isinstance(value, BoardDataSource):
            return value
        if isinstance(value, str) and value in {member.value for member in BoardDataSource}:
            return BoardDataSource(value)
        raise SEActivityScreenInvalidSource(
            f"Invalid source: {value!r}.", f"Must be one of: {', '.join(member.value for member in BoardDataSource)}."
        )

    @field_validator("data_age_s", mode="before")
    def validate_data_age_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``data_age_s`` is ``None`` or a whole number of at least ``DATA_AGE_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The seconds, or ``None``.

        Raises:
            SEActivityScreenInvalidDataAge: If the value is no integer, is a boolean or is below the minimum.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.DATA_AGE_S_MIN:
            raise SEActivityScreenInvalidDataAge(
                f"Invalid data_age_s: {value!r}.", f"Must be an integer of at least {cls.DATA_AGE_S_MIN}."
            )
        return value

    @field_validator("tool_unread", mode="before")
    def validate_tool_unread(cls, value: JsonValue) -> bool:
        """Check that ``tool_unread`` is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEActivityScreenInvalidToolUnread: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEActivityScreenInvalidToolUnread(f"Invalid tool_unread: {value!r}.", "Must be true or false.")
        return value

    @field_validator("host_unread", mode="before")
    def validate_host_unread(cls, value: JsonValue) -> bool:
        """Check that ``host_unread`` is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEActivityScreenInvalidHostUnread: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEActivityScreenInvalidHostUnread(f"Invalid host_unread: {value!r}.", "Must be true or false.")
        return value

    @field_validator("people", mode="before")
    def validate_people(cls, value: Union[JsonValue, List[ActivityPersonBlock]]) -> List[ActivityPersonBlock]:
        """Check that ``people`` is a list of ``ActivityPersonBlock`` or of their mappings.

        Args:
            value (Union[JsonValue, List[ActivityPersonBlock]]): The raw input.

        Returns:
            List[ActivityPersonBlock]: The models.

        Raises:
            SEActivityScreenInvalidPeople: If the value is no list, or an item is no model and no mapping.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(entry, (ActivityPersonBlock, dict)) for entry in value
        ):
            raise SEActivityScreenInvalidPeople(
                f"Invalid people: {value!r}.", "Must be a list of ActivityPersonBlock items."
            )
        return [
            entry if isinstance(entry, ActivityPersonBlock) else ActivityPersonBlock.model_validate(entry)
            for entry in value
        ]

    @field_validator("unknown", mode="before")
    def validate_unknown(cls, value: Union[JsonValue, List[ActivityUnknownLine]]) -> List[ActivityUnknownLine]:
        """Check that ``unknown`` is a list of ``ActivityUnknownLine`` or of their mappings.

        Args:
            value (Union[JsonValue, List[ActivityUnknownLine]]): The raw input.

        Returns:
            List[ActivityUnknownLine]: The models.

        Raises:
            SEActivityScreenInvalidUnknown: If the value is no list, or an item is no model and no mapping.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(entry, (ActivityUnknownLine, dict)) for entry in value
        ):
            raise SEActivityScreenInvalidUnknown(
                f"Invalid unknown: {value!r}.", "Must be a list of ActivityUnknownLine items."
            )
        return [
            entry if isinstance(entry, ActivityUnknownLine) else ActivityUnknownLine.model_validate(entry)
            for entry in value
        ]

    @field_validator("approvals", mode="before")
    def validate_approvals(cls, value: Union[JsonValue, List[ActivityApprovalLine]]) -> List[ActivityApprovalLine]:
        """Check that ``approvals`` is a list of ``ActivityApprovalLine`` or of their mappings.

        Args:
            value (Union[JsonValue, List[ActivityApprovalLine]]): The raw input.

        Returns:
            List[ActivityApprovalLine]: The models.

        Raises:
            SEActivityScreenInvalidApprovals: If the value is no list, or an item is no model and no mapping.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(entry, (ActivityApprovalLine, dict)) for entry in value
        ):
            raise SEActivityScreenInvalidApprovals(
                f"Invalid approvals: {value!r}.", "Must be a list of ActivityApprovalLine items."
            )
        return [
            entry if isinstance(entry, ActivityApprovalLine) else ActivityApprovalLine.model_validate(entry)
            for entry in value
        ]

    @field_validator("may_start", mode="before")
    def validate_may_start(cls, value: JsonValue) -> List[str]:
        """Check that ``may_start`` is a list of ticket ids, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ids.

        Raises:
            SEActivityScreenInvalidMayStart: If the value is no list, or holds an item that is no ticket id.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and re.fullmatch(cls.TICKET_ID_PATTERN, item.strip()) for item in value
        ):
            raise SEActivityScreenInvalidMayStart(
                f"Invalid may_start: {value!r}.", "Must be a list of ticket ids such as T6.12."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> List[str]:
        """Check that ``warnings`` is a list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings.

        Raises:
            SEActivityScreenInvalidWarnings: If the value is no list, or holds an item that is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEActivityScreenInvalidWarnings(
                f"Invalid warnings: {value!r}.", "Must be a list of non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @model_validator(mode="after")
    def validate_people_unique(self) -> ActivityScreen:  # noqa: N804
        """Check that no two people share a ``person_id``.

        Returns:
            ActivityScreen: The model.

        Raises:
            SEActivityScreenDuplicatePerson: If two people share a ``person_id``.
        """
        identifiers = [entry.person_id for entry in self.people]
        if len(identifiers) != len(set(identifiers)):
            raise SEActivityScreenDuplicatePerson(
                "Invalid people: a person is listed twice.", "Must list each person once."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def claim_count(self) -> int:
        """Count the claimed tickets, those of every person and the unknown ones.

        Returns:
            int: The number of ticket lines and unknown lines.
        """
        return sum(len(block.tickets) for block in self.people) + len(self.unknown)
