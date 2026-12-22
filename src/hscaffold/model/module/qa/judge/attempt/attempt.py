from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.judge.attempt.exception import (
    SEScriptAttemptFailedThenMismatch,
    SEScriptAttemptInvalidEvidence,
    SEScriptAttemptInvalidFailedThen,
    SEScriptAttemptInvalidOutcome,
    SEScriptAttemptInvalidPassed,
    SEScriptAttemptInvalidScenario,
)
from hscaffold.model.module.qa.model import QaModel


class ScriptAttempt(QaModel):
    """One play of the script of one scenario.

    Attributes:
        scenario (str): The scenario, a name without white space.
        passed (bool): True when every ``then`` line held.
        failed_then (Optional[int]): The index, from 0, of the ``then`` line that failed.
        outcome (str): The business outcome the script observed, compared between attempts.
        evidence (List[str]): The relative paths, with ``/``, of the evidence.
    """

    scenario: str = Field(description="The scenario the script belongs to.")
    passed: bool = Field(description="Whether every then line held.")
    failed_then: Optional[int] = Field(default=None, description="The index of the then line that failed.")
    outcome: str = Field(description="The business outcome the script observed.")
    evidence: List[str] = Field(default_factory=list, description="The relative paths of the evidence.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("scenario", mode="before")
    def validate_scenario(cls, value: JsonValue) -> str:
        """Check that ``scenario`` is a name without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEScriptAttemptInvalidScenario: If the value is no such name.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEScriptAttemptInvalidScenario(f"Invalid scenario: {value!r}.", "Must be a name without white space.")
        return text

    @field_validator("passed", mode="before")
    def validate_passed(cls, value: JsonValue) -> bool:
        """Check that ``passed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEScriptAttemptInvalidPassed: If the value is no boolean.
        """
        if not isinstance(value, bool):
            raise SEScriptAttemptInvalidPassed(f"Invalid passed: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("failed_then", mode="before")
    def validate_failed_then(cls, value: JsonValue) -> Optional[int]:
        """Check that ``failed-then`` is an integer of at least 0, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The index of the line, or ``None``.

        Raises:
            SEScriptAttemptInvalidFailedThen: If the value is no integer of at least 0.
        """
        if value is None:
            return None
        count = cls._count(value)
        if count is None:
            raise SEScriptAttemptInvalidFailedThen(
                f"Invalid failed-then: {value!r}.", "Must be an integer of at least 0."
            )
        return count

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> str:
        """Check that ``outcome`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped outcome.

        Raises:
            SEScriptAttemptInvalidOutcome: If the value is no non-empty string.
        """
        text = cls._text(value)
        if text is None:
            raise SEScriptAttemptInvalidOutcome(f"Invalid outcome: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: JsonValue) -> List[str]:
        """Check that ``evidence`` is a list of relative paths, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEScriptAttemptInvalidEvidence: If the value is no list of relative paths with ``/``.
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
            raise SEScriptAttemptInvalidEvidence(
                f"Invalid evidence: {value!r}.", "Must be a list of relative paths with forward slashes."
            )
        return paths

    @model_validator(mode="after")
    def check_failed_then(self) -> ScriptAttempt:  # noqa: N804
        """Check that ``failed-then`` is given for a failed attempt, and refused for a passed one.

        Returns:
            ScriptAttempt: This model.

        Raises:
            SEScriptAttemptFailedThenMismatch: If ``failed-then`` disagrees with ``passed``.
        """
        if not self.passed and self.failed_then is None:
            raise SEScriptAttemptFailedThenMismatch(
                "Invalid failed-then: None.", "Must be the index of the then line that failed when passed is false."
            )
        if self.passed and self.failed_then is not None:
            raise SEScriptAttemptFailedThenMismatch(
                f"Invalid failed-then: {self.failed_then!r}.", "Must be absent when passed is true."
            )
        return self
