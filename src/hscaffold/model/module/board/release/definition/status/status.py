from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState
from hscaffold.model.module.board.release.definition.exception import SEInvalidReleaseDefinitionException
from hscaffold.model.module.board.release.definition.status.exception import (
    SEReleaseStatusInvalidDefinition,
    SEReleaseStatusInvalidLeft,
    SEReleaseStatusInvalidState,
    SEReleaseStatusLeftMismatch,
)


class ReleaseStatus(BaseModel):
    """One release with its state, computed and never stored (E-F6-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        TICKET_ID_PATTERN (ClassVar[str]): The shape of a ticket id, its phase and ticket numbers captured.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        definition (ReleaseDefinition): The release.
        state (ReleaseDefinitionState): Where the release stands.
        left (List[str]): The tickets left before a pending release is reached, sorted.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    TICKET_ID_PATTERN: ClassVar[str] = r"^T(\d+)\.(\d{2})$"
    REQUIRED: ClassVar[List[str]] = ["definition", "state"]

    definition: ReleaseDefinition = Field(description="The release.")
    state: ReleaseDefinitionState = Field(description="Where the release stands.")
    left: List[str] = Field(default=[], description="The tickets left before a pending release is reached.")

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
        return {**{name: None for name in cls.REQUIRED}, **data}

    @field_validator("definition", mode="before")
    def validate_definition(cls, value: JsonValue) -> ReleaseDefinition:
        """Check that ``definition`` is a ``ReleaseDefinition`` or its mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReleaseDefinition: The release.

        Raises:
            SEReleaseStatusInvalidDefinition: If the value is neither, or the mapping is no valid release.
        """
        if isinstance(value, ReleaseDefinition):
            return value
        cause = f"Invalid definition: {value!r}."
        action = "Must be a release definition or its mapping."
        if not isinstance(value, dict):
            raise SEReleaseStatusInvalidDefinition(cause, action)
        try:
            return ReleaseDefinition.model_validate(value)
        except (SEInvalidReleaseDefinitionException, ValidationError) as error:
            raise SEReleaseStatusInvalidDefinition(cause, action) from error

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> ReleaseDefinitionState:
        """Check that ``state`` is a ``ReleaseDefinitionState`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReleaseDefinitionState: The state.

        Raises:
            SEReleaseStatusInvalidState: If the value is no state.
        """
        if isinstance(value, ReleaseDefinitionState):
            return value
        if isinstance(value, str) and value in {member.value for member in ReleaseDefinitionState}:
            return ReleaseDefinitionState(value)
        raise SEReleaseStatusInvalidState(
            f"Invalid state: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ReleaseDefinitionState)}.",
        )

    @field_validator("left", mode="before")
    def validate_left(cls, value: JsonValue) -> List[str]:
        """Check that ``left`` is a list of distinct ticket ids, ``None`` giving the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The ids, sorted by phase number then ticket number.

        Raises:
            SEReleaseStatusInvalidLeft: If the value is no such list.
        """
        if value is None:
            return []
        items = value if isinstance(value, (list, tuple)) else None
        matches = [
            match
            for item in items or []
            if isinstance(item, str) and (match := re.fullmatch(cls.TICKET_ID_PATTERN, item))
        ]
        if items is None or len(matches) != len(items) or len({match[0] for match in matches}) != len(matches):
            raise SEReleaseStatusInvalidLeft(f"Invalid left: {value!r}.", "Must be a list of distinct ticket ids.")
        return [match[0] for match in sorted(matches, key=lambda match: (int(match[1]), int(match[2])))]

    @model_validator(mode="after")
    def validate_consistency(self) -> ReleaseStatus:  # noqa: N804
        """Check that only a pending release lists tickets left.

        Returns:
            ReleaseStatus: The model.

        Raises:
            SEReleaseStatusLeftMismatch: If ``left`` is not empty and the release is not pending.
        """
        if self.left and self.state is not ReleaseDefinitionState.PENDING:
            raise SEReleaseStatusLeftMismatch(
                f"Invalid left: {self.left!r}.", "Must be empty unless the release is pending."
            )
        return self
