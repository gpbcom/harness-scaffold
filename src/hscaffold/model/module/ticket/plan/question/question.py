from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind
from hscaffold.model.module.ticket.plan.question.exception import (
    SEPlanQuestionInvalidFinding,
    SEPlanQuestionInvalidKind,
    SEPlanQuestionInvalidOptions,
    SEPlanQuestionInvalidSubject,
    SEPlanQuestionInvalidTarget,
    SEPlanQuestionInvalidTaskIds,
)


class PlanQuestion(BaseModel):
    """A question the plan check asks about what a plan seems to miss (BR-F5-14, D47).

    Attributes:
        OPTIONS_MIN (ClassVar[int]): The fewest options.
        OPTIONS_MAX (ClassVar[int]): The most options.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        kind (PlanQuestionKind): What the plan seems to miss.
        subject (str): The requirement ID, or the changed paths joined with ``", "``.
        finding (str): One sentence saying what seems missing.
        options (List[PlanQuestionAnswer]): The answers offered, the recommended one first.
        task_ids (List[str]): The tasks the question is about.
        target (Optional[str]): The path proposed for the edit.
    """

    OPTIONS_MIN: ClassVar[int] = 2
    OPTIONS_MAX: ClassVar[int] = 4

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    kind: PlanQuestionKind = Field(description="What the plan seems to miss.")
    subject: str = Field(description="The requirement ID, or the changed paths joined with a comma.")
    finding: str = Field(description="One sentence saying what seems missing.")
    options: List[PlanQuestionAnswer] = Field(description="The answers offered, the recommended one first.")
    task_ids: List[str] = Field(default_factory=list, description="The tasks the question is about.")
    target: Optional[str] = Field(default=None, description="The path proposed for the edit.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def recommended(self) -> PlanQuestionAnswer:
        """Return the recommended answer.

        Returns:
            PlanQuestionAnswer: The first option.
        """
        return self.options[0]

    @property
    def key(self) -> str:
        """Return the key that identifies the question.

        Returns:
            str: The kind and the subject, such as ``requirement REQ-T01-02``.
        """
        return f"{self.kind.value} {self.subject}"

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PlanQuestionKind:
        """Check that ``kind`` is a plan question kind.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PlanQuestionKind: The kind.

        Raises:
            SEPlanQuestionInvalidKind: If the value is no kind.
        """
        allowed = [kind.value for kind in PlanQuestionKind]
        if isinstance(value, PlanQuestionKind):
            return value
        if isinstance(value, str) and value in allowed:
            return PlanQuestionKind(value)
        raise SEPlanQuestionInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEPlanQuestionInvalidSubject: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPlanQuestionInvalidSubject(f"Invalid subject: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("finding", mode="before")
    def validate_finding(cls, value: JsonValue) -> str:
        """Check that ``finding`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped finding.

        Raises:
            SEPlanQuestionInvalidFinding: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPlanQuestionInvalidFinding(f"Invalid finding: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> List[PlanQuestionAnswer]:
        """Check the options.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[PlanQuestionAnswer]: The options.

        Raises:
            SEPlanQuestionInvalidOptions: If the value is no list, holds no answer, is too short or too long,
                repeats an answer or lacks ``keep`` or ``other``.
        """
        allowed = [answer.value for answer in PlanQuestionAnswer]
        if not isinstance(value, list) or any(
            not isinstance(item, PlanQuestionAnswer) and not (isinstance(item, str) and item in allowed)
            for item in value
        ):
            raise SEPlanQuestionInvalidOptions(
                f"Invalid options: {value!r}.", f"Must be a list of answers among {', '.join(allowed)}."
            )
        options = [PlanQuestionAnswer(str(item)) for item in value]
        if (
            not cls.OPTIONS_MIN <= len(options) <= cls.OPTIONS_MAX
            or len(set(options)) != len(options)
            or PlanQuestionAnswer.KEEP not in options
            or PlanQuestionAnswer.OTHER not in options
        ):
            raise SEPlanQuestionInvalidOptions(
                f"Invalid options: {value!r}.",
                f"Must hold {cls.OPTIONS_MIN} to {cls.OPTIONS_MAX} distinct answers, with keep and other.",
            )
        return options

    @field_validator("task_ids", mode="before")
    def validate_task_ids(cls, value: JsonValue) -> List[str]:
        """Check the task IDs, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped task IDs.

        Raises:
            SEPlanQuestionInvalidTaskIds: If the value is no list, holds an empty or non-string item or repeats one.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEPlanQuestionInvalidTaskIds(f"Invalid task_ids: {value!r}.", "Must be a list of non-empty strings.")
        task_ids = [str(item).strip() for item in value]
        if len(set(task_ids)) != len(task_ids):
            raise SEPlanQuestionInvalidTaskIds(f"Invalid task_ids: {value!r}.", "Must hold distinct task IDs.")
        return task_ids

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> Optional[str]:
        """Check that ``target`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped target, or ``None``.

        Raises:
            SEPlanQuestionInvalidTarget: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPlanQuestionInvalidTarget(f"Invalid target: {value!r}.", "Must be a non-empty string.")
        return value.strip()
