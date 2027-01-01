from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.verdict.reuse.exception import (
    SEVerdictReuseInvalidMergeCommit,
    SEVerdictReuseInvalidRun,
)


class VerdictReuse(BaseModel):
    """Where a reused verdict comes from (REQ-T06-32).

    Attributes:
        RUN_PATTERN (str): The pattern of a done-check run ID, its UTC time written with ``%Y%m%dT%H%M%S%fZ``.
        COMMIT_PATTERN (str): The pattern of a commit ID, a SHA-1 or SHA-256 in lowercase hexadecimal.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        run (str): The ID of the run whose passing verdict was reused.
        merge_commit (str): The commit of the base branch the merge was checked onto, written under ``merge-commit``.
    """

    RUN_PATTERN: ClassVar[str] = r"^\d{8}T\d{12}Z$"
    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    run: str = Field(description="The ID of the run whose passing verdict was reused.")
    merge_commit: str = Field(description="The commit of the base branch the merge was checked onto.")

    @field_validator("run", mode="before")
    def validate_run(cls, value: JsonValue) -> str:
        """Check that ``run`` is a run ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped run ID.

        Raises:
            SEVerdictReuseInvalidRun: If the value is no run ID.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.RUN_PATTERN, value.strip()):
            raise SEVerdictReuseInvalidRun(f"Invalid run: {value!r}.", f"Must match {cls.RUN_PATTERN}.")
        return value.strip()

    @field_validator("merge_commit", mode="before")
    def validate_merge_commit(cls, value: JsonValue) -> str:
        """Check that ``merge_commit`` is a commit ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped commit ID.

        Raises:
            SEVerdictReuseInvalidMergeCommit: If the value is no commit ID.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.COMMIT_PATTERN, value.strip()):
            raise SEVerdictReuseInvalidMergeCommit(
                f"Invalid merge_commit: {value!r}.",
                "Must be 40 or 64 lowercase hexadecimal characters.",
            )
        return value.strip()
