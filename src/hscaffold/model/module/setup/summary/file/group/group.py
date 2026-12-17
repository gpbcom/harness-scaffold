from __future__ import annotations

# Standard library imports
from pathlib import PurePosixPath
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.model.module.setup.summary.file.group.exception import (
    SESummaryFileGroupInvalidKind,
    SESummaryFileGroupInvalidPaths,
    SESummaryFileGroupInvalidSource,
    SESummaryFileGroupInvalidStep,
)


class SummaryFileGroup(BaseModel):
    """The files one source will write, as the summary lists them.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        kind (SummaryGroupKind): The kind of the source.
        source (str): The pack id, the AI tool id or ``harness``.
        step (SummaryStep): The wizard step that chose the source.
        paths (List[str]): The relative POSIX paths the source writes, distinct.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: SummaryGroupKind = Field(description="The kind of the source.")
    source: str = Field(description="The pack id, the AI tool id or harness.")
    step: SummaryStep = Field(description="The wizard step that chose the source.")
    paths: List[str] = Field(default_factory=list, description="The relative POSIX paths the source writes.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> JsonValue:
        """Check that ``kind`` is a group kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The kind, as a ``SummaryGroupKind`` or its value.

        Raises:
            SESummaryFileGroupInvalidKind: If the value is no group kind.
        """
        if isinstance(value, SummaryGroupKind):
            return value
        if not isinstance(value, str) or value not in {kind.value for kind in SummaryGroupKind}:
            raise SESummaryFileGroupInvalidKind(f"Invalid kind: {value!r}.", "Must be a summary group kind.")
        return value

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> JsonValue:
        """Check that ``source`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped source.

        Raises:
            SESummaryFileGroupInvalidSource: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESummaryFileGroupInvalidSource(f"Invalid source: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("step", mode="before")
    def validate_step(cls, value: JsonValue) -> JsonValue:
        """Check that ``step`` is a wizard step or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The step, as a ``SummaryStep`` or its value.

        Raises:
            SESummaryFileGroupInvalidStep: If the value is no wizard step.
        """
        if isinstance(value, SummaryStep):
            return value
        if not isinstance(value, str) or value not in {step.value for step in SummaryStep}:
            raise SESummaryFileGroupInvalidStep(f"Invalid step: {value!r}.", "Must be a summary step.")
        return value

    @field_validator("paths", mode="before")
    def validate_paths(cls, value: JsonValue) -> JsonValue:
        """Check that ``paths`` are distinct relative POSIX paths, strip them and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped paths.

        Raises:
            SESummaryFileGroupInvalidPaths: If the value is no list, or an item is no relative POSIX path, or repeats.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SESummaryFileGroupInvalidPaths(f"Invalid paths: {value!r}.", "Must be a list.")
        paths: List[JsonValue] = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise SESummaryFileGroupInvalidPaths(f"Invalid path: {item!r}.", "Must be a non-empty string.")
            path = item.strip()
            if path.startswith("/") or "\\" in path or ".." in PurePosixPath(path).parts:
                raise SESummaryFileGroupInvalidPaths(f"Invalid path: {path!r}.", "Must be a relative POSIX path.")
            if path in paths:
                raise SESummaryFileGroupInvalidPaths(f"Invalid path: {path!r}.", "Must not be repeated.")
            paths.append(path)
        return paths
