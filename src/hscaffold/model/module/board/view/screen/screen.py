from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import BoardDataSource
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.screen.exception import (
    SEBoardScreenDuplicatePhase,
    SEBoardScreenInvalidAdvice,
    SEBoardScreenInvalidDataAge,
    SEBoardScreenInvalidPhases,
    SEBoardScreenInvalidProject,
    SEBoardScreenInvalidSource,
    SEBoardScreenInvalidTool,
    SEBoardScreenInvalidToolUnread,
    SEBoardScreenInvalidWarnings,
)


class BoardScreen(BaseModel):
    """The whole board screen, which is also the ``--json`` document (UC-F6-03, S-F6-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        ADVICE_MAX (ClassVar[int]): The most advice lines.
        DATA_AGE_S_MIN (ClassVar[int]): The lowest age of the data, in seconds.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        project (str): The name of the project.
        tool (Optional[str]): The configured project-management tool, ``None`` when there is no tool.
        source (BoardDataSource): Where the columns come from.
        data_age_s (Optional[int]): The age of the cached columns, in whole seconds.
        tool_unread (bool): ``True`` when ``--sync`` could not read the tool.
        phases (List[BoardPhaseBlock]): The phase blocks.
        warnings (List[str]): The warnings of the screen.
        advice (List[str]): The advice lines of the screen.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    ADVICE_MAX: ClassVar[int] = 3
    DATA_AGE_S_MIN: ClassVar[int] = 0
    REQUIRED: ClassVar[Dict[str, str]] = {"project": "project"}

    project: str = Field(description="The name of the project.")
    tool: Optional[str] = Field(default=None, description="The configured project-management tool.")
    source: BoardDataSource = Field(default=BoardDataSource.FILES, description="Where the columns come from.")
    data_age_s: Optional[int] = Field(default=None, description="The age of the cached columns, in whole seconds.")
    tool_unread: bool = Field(default=False, description="Whether --sync could not read the tool.")
    phases: List[BoardPhaseBlock] = Field(default=[], description="The phase blocks.")
    warnings: List[str] = Field(default=[], description="The warnings of the screen.")
    advice: List[str] = Field(default=[], description="The advice lines of the screen.")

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
            SEBoardScreenInvalidProject: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardScreenInvalidProject(f"Invalid project: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> Optional[str]:
        """Check that ``tool`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEBoardScreenInvalidTool: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardScreenInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> BoardDataSource:
        """Check that ``source`` is a ``BoardDataSource`` or its exact value, and give ``None`` the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BoardDataSource: The member.

        Raises:
            SEBoardScreenInvalidSource: If the value is neither a ``BoardDataSource`` nor one of its values.
        """
        if value is None:
            return BoardDataSource.FILES
        if isinstance(value, BoardDataSource):
            return value
        if isinstance(value, str) and value in {member.value for member in BoardDataSource}:
            return BoardDataSource(value)
        raise SEBoardScreenInvalidSource(
            f"Invalid source: {value!r}.", f"Must be one of: {', '.join(member.value for member in BoardDataSource)}."
        )

    @field_validator("data_age_s", mode="before")
    def validate_data_age_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``data_age_s`` is a whole number of at least ``DATA_AGE_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The number, or the default.

        Raises:
            SEBoardScreenInvalidDataAge: If the value is no integer, is a boolean or is below the minimum.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.DATA_AGE_S_MIN:
            raise SEBoardScreenInvalidDataAge(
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
            SEBoardScreenInvalidToolUnread: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEBoardScreenInvalidToolUnread(f"Invalid tool_unread: {value!r}.", "Must be true or false.")
        return value

    @field_validator("phases", mode="before")
    def validate_phases(cls, value: JsonValue) -> List[BoardPhaseBlock]:
        """Check that ``phases`` is a list of ``BoardPhaseBlock`` or of their mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[BoardPhaseBlock]: The models.

        Raises:
            SEBoardScreenInvalidPhases: If the value is no list, or holds an item that is no model and no mapping.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (BoardPhaseBlock, dict)) for item in value):
            raise SEBoardScreenInvalidPhases(f"Invalid phases: {value!r}.", "Must be a list of BoardPhaseBlock items.")
        return [item if isinstance(item, BoardPhaseBlock) else BoardPhaseBlock.model_validate(item) for item in value]

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> List[str]:
        """Check that ``warnings`` is a list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings.

        Raises:
            SEBoardScreenInvalidWarnings: If the value is no list, or holds an item that is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEBoardScreenInvalidWarnings(f"Invalid warnings: {value!r}.", "Must be a list of non-empty strings.")
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("advice", mode="before")
    def validate_advice(cls, value: JsonValue) -> List[str]:
        """Check that ``advice`` is a short list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped lines.

        Raises:
            SEBoardScreenInvalidAdvice: If the value is no list of non-empty strings, or holds more than ``ADVICE_MAX``.
        """
        if value is None:
            return []
        if (
            not isinstance(value, (list, tuple))
            or len(value) > cls.ADVICE_MAX
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SEBoardScreenInvalidAdvice(
                f"Invalid advice: {value!r}.", f"Must be a list of at most {cls.ADVICE_MAX} non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @model_validator(mode="after")
    def validate_phases_unique(self) -> BoardScreen:  # noqa: N804
        """Check that no two phases share an id.

        Returns:
            BoardScreen: The model.

        Raises:
            SEBoardScreenDuplicatePhase: If two phases share a ``roadmap_id``.
        """
        identifiers = [block.roadmap_id for block in self.phases]
        if len(identifiers) != len(set(identifiers)):
            raise SEBoardScreenDuplicatePhase("Invalid phases: a phase is listed twice.", "Must list each phase once.")
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def count(self, state: TicketState) -> int:
        """Count the lines of one state across every phase.

        Args:
            state (TicketState): The state.

        Returns:
            int: The number of lines in that state.
        """
        return sum(len(block.in_state(state)) for block in self.phases)
