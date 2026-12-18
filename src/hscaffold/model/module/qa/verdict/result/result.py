from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.result.exception import (
    SEScriptResultFailedThenMismatch,
    SEScriptResultInvalidAttempts,
    SEScriptResultInvalidEvidence,
    SEScriptResultInvalidFailedThen,
    SEScriptResultInvalidId,
    SEScriptResultInvalidStatus,
)


class ScriptResult(QaModel):
    """The result of the script of one scenario.

    Attributes:
        id (str): The scenario, a name without white space.
        status (ScriptStatus): How the script ended.
        attempts (int): How many times the script ran, at least 1.
        failed_then (Optional[int]): The index, from 0, of the ``then`` line that failed.
        evidence (List[str]): The relative paths, with ``/``, of the evidence.
    """

    id: str = Field(description="The scenario the script belongs to.")
    status: ScriptStatus = Field(description="How the script ended.")
    attempts: int = Field(description="How many times the script ran.")
    failed_then: Optional[int] = Field(default=None, description="The index of the then line that failed.")
    evidence: List[str] = Field(default_factory=list, description="The relative paths of the evidence.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a name without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEScriptResultInvalidId: If the value is no such name.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEScriptResultInvalidId(f"Invalid id: {value!r}.", "Must be a name without white space.")
        return text

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> ScriptStatus:
        """Check that ``status`` is a script status or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScriptStatus: The status.

        Raises:
            SEScriptResultInvalidStatus: If the value is no script status.
        """
        status = cls._member(value, ScriptStatus)
        if status is None:
            allowed = ", ".join(member.value for member in ScriptStatus)
            raise SEScriptResultInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {allowed}.")
        return status

    @field_validator("attempts", mode="before")
    def validate_attempts(cls, value: JsonValue) -> int:
        """Check that ``attempts`` is an integer of at least 1.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of attempts.

        Raises:
            SEScriptResultInvalidAttempts: If the value is no integer of at least 1.
        """
        count = cls._count(value, 1)
        if count is None:
            raise SEScriptResultInvalidAttempts(f"Invalid attempts: {value!r}.", "Must be an integer of at least 1.")
        return count

    @field_validator("failed_then", mode="before")
    def validate_failed_then(cls, value: JsonValue) -> Optional[int]:
        """Check that ``failed-then`` is an integer of at least 0, and read ``None`` as no line.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The index of the line, or ``None``.

        Raises:
            SEScriptResultInvalidFailedThen: If the value is no integer of at least 0.
        """
        if value is None:
            return None
        count = cls._count(value)
        if count is None:
            raise SEScriptResultInvalidFailedThen(
                f"Invalid failed-then: {value!r}.", "Must be an integer of at least 0."
            )
        return count

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: JsonValue) -> List[str]:
        """Check that ``evidence`` is a list of relative paths, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEScriptResultInvalidEvidence: If the value is no list of relative paths with ``/``.
        """
        if value is None:
            return []
        paths: List[str] = []
        if isinstance(value, (list, tuple)):
            for item in value:
                path = cls._path(item)
                if path is not None:
                    paths.append(path)
        if not isinstance(value, (list, tuple)) or len(paths) != len(value):
            raise SEScriptResultInvalidEvidence(
                f"Invalid evidence: {value!r}.", "Must be a list of relative paths with forward slashes."
            )
        return paths

    @model_validator(mode="after")
    def check_failed_then(self) -> ScriptResult:  # noqa: N804
        """Check that ``failed-then`` is given for a failed script, and refused for a passed one.

        Returns:
            ScriptResult: This model.

        Raises:
            SEScriptResultFailedThenMismatch: If ``failed-then`` disagrees with the ``status``.
        """
        if self.status is ScriptStatus.FAIL and self.failed_then is None:
            raise SEScriptResultFailedThenMismatch(
                "Invalid failed-then: None.", "Must be the index of the then line that failed when status is fail."
            )
        if self.status is ScriptStatus.PASS and self.failed_then is not None:
            raise SEScriptResultFailedThenMismatch(
                f"Invalid failed-then: {self.failed_then!r}.", "Must be absent when status is pass."
            )
        return self
