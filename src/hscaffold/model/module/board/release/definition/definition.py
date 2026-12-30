from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.model.module.board.release.definition.exception import (
    SEReleaseDefinitionInvalidArtefacts,
    SEReleaseDefinitionInvalidLine,
    SEReleaseDefinitionInvalidName,
    SEReleaseDefinitionInvalidStep,
    SEReleaseDefinitionInvalidStepKind,
    SEReleaseDefinitionInvalidVersion,
    SEReleaseDefinitionMixedStep,
)


class ReleaseDefinition(BaseModel):
    """One valid release of the releases page (E-F6-05, BR-F6-10).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        VERSION_PATTERN (ClassVar[str]): The shape of a version.
        ID_PATTERN (ClassVar[str]): The shape of a phase, epic or ticket id.
        LINE_MIN (ClassVar[int]): The smallest line number.
        ALL (ClassVar[str]): The artefact that stands for every artefact.
        NONE (ClassVar[str]): The artefact that stands for no artefact.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        STEP_PREFIXES (ClassVar[Dict[ReleaseStepKind, str]]): The prefix of the ids of each kind of step.
        version (str): The version of the release.
        name (str): The name of the release.
        step_kind (ReleaseStepKind): The kind of the step that reaches the release.
        step (List[str]): The ids of the step, in the order written.
        artefacts (List[str]): The artefacts, the empty list meaning every artefact declared.
        line (int): The line of the release in its page, from ``LINE_MIN``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    VERSION_PATTERN: ClassVar[str] = r"^\d+\.\d+\.\d+$"
    ID_PATTERN: ClassVar[str] = r"^(P\d+|E\d+\.\d+|T\d+\.\d{2})$"
    LINE_MIN: ClassVar[int] = 1
    ALL: ClassVar[str] = "all"
    NONE: ClassVar[str] = "none"
    REQUIRED: ClassVar[List[str]] = ["version", "name", "step_kind", "step", "line"]
    STEP_PREFIXES: ClassVar[Dict[ReleaseStepKind, str]] = {
        ReleaseStepKind.EPIC: "E",
        ReleaseStepKind.PHASE: "P",
        ReleaseStepKind.TICKETS: "T",
    }

    version: str = Field(description="The version of the release, such as 1.0.0.")
    name: str = Field(description="The name of the release.")
    step_kind: ReleaseStepKind = Field(description="The kind of the step that reaches the release.")
    step: List[str] = Field(description="The ids of the step, in the order written.")
    artefacts: List[str] = Field(default=[], description="The artefacts, empty meaning every artefact declared.")
    line: int = Field(description="The line of the release in its page.")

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

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` matches ``VERSION_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEReleaseDefinitionInvalidVersion: If the value is no version.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.VERSION_PATTERN, text):
            raise SEReleaseDefinitionInvalidVersion(f"Invalid version: {value!r}.", "Must be a version such as 1.0.0.")
        return text

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseDefinitionInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEReleaseDefinitionInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("step_kind", mode="before")
    def validate_step_kind(cls, value: JsonValue) -> ReleaseStepKind:
        """Check that ``step_kind`` is a ``ReleaseStepKind`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReleaseStepKind: The kind.

        Raises:
            SEReleaseDefinitionInvalidStepKind: If the value is no kind of step.
        """
        if isinstance(value, ReleaseStepKind):
            return value
        if isinstance(value, str) and value in {member.value for member in ReleaseStepKind}:
            return ReleaseStepKind(value)
        raise SEReleaseDefinitionInvalidStepKind(
            f"Invalid step_kind: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ReleaseStepKind)}.",
        )

    @field_validator("step", mode="before")
    def validate_step(cls, value: JsonValue) -> List[str]:
        """Check that ``step`` is a non-empty list of distinct phase, epic or ticket ids.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The ids, in the order given.

        Raises:
            SEReleaseDefinitionInvalidStep: If the value is no such list.
        """
        items = value if isinstance(value, (list, tuple)) else []
        ids = [item for item in items if isinstance(item, str) and re.fullmatch(cls.ID_PATTERN, item)]
        if not ids or len(ids) != len(items) or len(set(ids)) != len(ids):
            raise SEReleaseDefinitionInvalidStep(
                f"Invalid step: {value!r}.", "Must be a non-empty list of distinct phase, epic or ticket ids."
            )
        return ids

    @field_validator("artefacts", mode="before")
    def validate_artefacts(cls, value: JsonValue) -> List[str]:
        """Check that ``artefacts`` is a list of distinct non-empty strings, ``None`` giving the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped artefacts.

        Raises:
            SEReleaseDefinitionInvalidArtefacts: If the value is no such list.
        """
        if value is None:
            return []
        items = value if isinstance(value, (list, tuple)) else None
        names = [item.strip() for item in items or [] if isinstance(item, str) and item.strip()]
        if items is None or len(names) != len(items) or len(set(names)) != len(names):
            raise SEReleaseDefinitionInvalidArtefacts(
                f"Invalid artefacts: {value!r}.", "Must be a list of distinct non-empty strings."
            )
        return names

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEReleaseDefinitionInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEReleaseDefinitionInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @model_validator(mode="after")
    def validate_consistency(self) -> ReleaseDefinition:  # noqa: N804
        """Check that the ids of ``step`` match ``step_kind`` and their number.

        Returns:
            ReleaseDefinition: The model.

        Raises:
            SEReleaseDefinitionMixedStep: If an id is of another kind, or a phase or epic step holds several.
        """
        prefix = self.STEP_PREFIXES[self.step_kind]
        single = self.step_kind is not ReleaseStepKind.TICKETS
        if any(item[0] != prefix for item in self.step) or (single and len(self.step) != 1):
            raise SEReleaseDefinitionMixedStep(
                f"Invalid step: {self.step!r}.",
                "Must be one phase id, one epic id, or ticket ids, as step_kind says.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def tag(self) -> str:
        """Give the Git tag of the release.

        Returns:
            str: The version after a ``v``.
        """
        return f"v{self.version}"
