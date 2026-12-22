from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.attempt.exception import SEInvalidScriptAttemptException
from hscaffold.model.module.qa.judge.enums import RerunOutcome
from hscaffold.model.module.qa.judge.rerun.exception import (
    SEScriptRerunAttemptsMismatch,
    SEScriptRerunInvalidAttempts,
    SEScriptRerunInvalidOutcome,
    SEScriptRerunInvalidResult,
    SEScriptRerunOutcomeMismatch,
)
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.result.exception import SEInvalidScriptResultException
from hscaffold.model.module.qa.verdict.result.result import ScriptResult


class ScriptRerun(QaModel):
    """A failed script and every attempt made of it.

    Attributes:
        result (ScriptResult): The result of the script.
        attempts (List[ScriptAttempt]): Every attempt, at least one.
        outcome (RerunOutcome): What the attempts showed.
    """

    result: ScriptResult = Field(description="The result of the script.")
    attempts: List[ScriptAttempt] = Field(description="Every attempt made of the script.")
    outcome: RerunOutcome = Field(description="What the attempts showed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("result", mode="before")
    def validate_result(cls, value: JsonValue) -> ScriptResult:
        """Check that ``result`` is a valid script result.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScriptResult: The result.

        Raises:
            SEScriptRerunInvalidResult: If the value is no mapping or script result, or is invalid.
        """
        if isinstance(value, ScriptResult):
            return value
        if isinstance(value, dict):
            try:
                return ScriptResult.model_validate(value)
            except (SEInvalidScriptResultException, ValidationError) as error:
                raise SEScriptRerunInvalidResult(
                    f"Invalid result: {value!r}.", "Must be a valid script result."
                ) from error
        raise SEScriptRerunInvalidResult(f"Invalid result: {value!r}.", "Must be a valid script result.")

    @field_validator("attempts", mode="before")
    def validate_attempts(cls, value: JsonValue) -> List[ScriptAttempt]:
        """Check that ``attempts`` is a list of at least one valid attempt.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ScriptAttempt]: The attempts.

        Raises:
            SEScriptRerunInvalidAttempts: If the value is no list, is empty, or an item is no valid attempt.
        """
        attempts: List[ScriptAttempt] = []
        if isinstance(value, (list, tuple)):
            for item in value:
                if isinstance(item, ScriptAttempt):
                    attempts.append(item)
                    continue
                if not isinstance(item, dict):
                    break
                try:
                    attempts.append(ScriptAttempt.model_validate(item))
                except (SEInvalidScriptAttemptException, ValidationError) as error:
                    raise SEScriptRerunInvalidAttempts(
                        f"Invalid attempts: {value!r}.", "Must be a list of at least one valid attempt."
                    ) from error
        if not isinstance(value, (list, tuple)) or not attempts or len(attempts) != len(value):
            raise SEScriptRerunInvalidAttempts(
                f"Invalid attempts: {value!r}.", "Must be a list of at least one valid attempt."
            )
        return attempts

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> RerunOutcome:
        """Check that ``outcome`` is a re-run outcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RerunOutcome: The outcome.

        Raises:
            SEScriptRerunInvalidOutcome: If the value is no re-run outcome.
        """
        outcome = cls._member(value, RerunOutcome)
        if outcome is None:
            allowed = ", ".join(member.value for member in RerunOutcome)
            raise SEScriptRerunInvalidOutcome(f"Invalid outcome: {value!r}.", f"Must be one of {allowed}.")
        return outcome

    @model_validator(mode="after")
    def check_rerun(self) -> ScriptRerun:  # noqa: N804
        """Check that the attempts and the outcome agree with the result.

        Returns:
            ScriptRerun: This model.

        Raises:
            SEScriptRerunAttemptsMismatch: If the attempts differ in number or scenario from the result.
            SEScriptRerunOutcomeMismatch: If the outcome disagrees with the attempts or the result.
        """
        if len(self.attempts) != self.result.attempts:
            raise SEScriptRerunAttemptsMismatch(
                f"Invalid attempts: {len(self.attempts)} given.", f"Must be {self.result.attempts}, as in the result."
            )
        for attempt in self.attempts:
            if attempt.scenario != self.result.id:
                raise SEScriptRerunAttemptsMismatch(
                    f"Invalid attempts: scenario {attempt.scenario!r}.",
                    f"Must be {self.result.id!r}, as in the result.",
                )
        any_passed = any(attempt.passed for attempt in self.attempts)
        if (self.outcome is RerunOutcome.REAL_FAILURE) == any_passed:
            raise SEScriptRerunOutcomeMismatch(
                f"Invalid outcome: {self.outcome.value!r}.", "Must be real-failure exactly when no attempt passed."
            )
        expected = ScriptStatus.FAIL if self.outcome is RerunOutcome.REAL_FAILURE else ScriptStatus.FLAKY
        if self.result.status is not expected:
            raise SEScriptRerunOutcomeMismatch(
                f"Invalid outcome: {self.outcome.value!r}.", f"Must go with a result of status {expected.value}."
            )
        return self
