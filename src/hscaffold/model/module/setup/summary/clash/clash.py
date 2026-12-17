from __future__ import annotations

# Standard library imports
from pathlib import PurePosixPath
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.summary.clash.exception import (
    SESummaryClashInvalidPath,
    SESummaryClashInvalidSources,
    SESummaryClashInvalidSteps,
)
from hscaffold.model.module.setup.summary.enums import SummaryStep


class SummaryClash(BaseModel):
    """A file that two sources claim, which the summary shows before anything is written.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        path (str): The relative POSIX path claimed twice.
        sources (List[str]): At least two distinct sources, in the order they claimed it.
        steps (List[SummaryStep]): At least one distinct step, in the order of the sources.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The relative POSIX path claimed twice.")
    sources: List[str] = Field(description="At least two distinct sources, in the order they claimed the path.")
    steps: List[SummaryStep] = Field(description="At least one distinct step, in the order of the sources.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> JsonValue:
        """Check that ``path`` is a relative POSIX path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped path.

        Raises:
            SESummaryClashInvalidPath: If the value is no string, is empty or is no relative POSIX path.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESummaryClashInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        path = value.strip()
        if path.startswith("/") or "\\" in path or ".." in PurePosixPath(path).parts:
            raise SESummaryClashInvalidPath(f"Invalid path: {path!r}.", "Must be a relative POSIX path.")
        return path

    @field_validator("sources", mode="before")
    def validate_sources(cls, value: JsonValue) -> JsonValue:
        """Check that ``sources`` holds at least two distinct non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped sources.

        Raises:
            SESummaryClashInvalidSources: If the value is no list, holds a bad item, or has under two distinct ones.
        """
        if not isinstance(value, (list, tuple)):
            raise SESummaryClashInvalidSources(f"Invalid sources: {value!r}.", "Must be a list.")
        sources: List[JsonValue] = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise SESummaryClashInvalidSources(f"Invalid source: {item!r}.", "Must be a non-empty string.")
            sources.append(item.strip())
        if len(set(map(str, sources))) != len(sources) or len(sources) < 2:
            raise SESummaryClashInvalidSources(f"Invalid sources: {sources!r}.", "Must hold two distinct sources.")
        return sources

    @field_validator("steps", mode="before")
    def validate_steps(cls, value: JsonValue) -> JsonValue:
        """Check that ``steps`` holds at least one distinct wizard step.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The steps, as given.

        Raises:
            SESummaryClashInvalidSteps: If the value is no list, is empty, holds a bad step or repeats one.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SESummaryClashInvalidSteps(f"Invalid steps: {value!r}.", "Must be a non-empty list.")
        valid = {step.value for step in SummaryStep}
        steps = [str(item) if isinstance(item, SummaryStep) else item for item in value]
        if any(not isinstance(step, str) or step not in valid for step in steps):
            raise SESummaryClashInvalidSteps(f"Invalid steps: {value!r}.", "Must be summary steps.")
        if len(set(map(str, steps))) != len(steps):
            raise SESummaryClashInvalidSteps(f"Invalid steps: {value!r}.", "Must be distinct.")
        return list(value)
