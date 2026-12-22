from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.answer.exception import (
    SEReviewAnswerInvalidFindings,
    SEReviewAnswerInvalidVerdict,
    SEReviewAnswerVerdictMismatch,
)
from hscaffold.model.module.ticket.review.enums import ReviewDecision
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding


class ReviewAnswer(BaseModel):
    """The structured answer of the reviewer: a verdict and its findings (UC-F5-06).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        verdict (ReviewDecision): Approve, or changes.
        findings (List[ReviewFinding]): The findings, blocking and follow-up.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    verdict: ReviewDecision = Field(description="Approve, or changes.")
    findings: List[ReviewFinding] = Field(default=[], description="The findings, blocking and follow-up.")

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> ReviewDecision:
        """Check that ``verdict`` is a ``ReviewDecision`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReviewDecision: The verdict.

        Raises:
            SEReviewAnswerInvalidVerdict: If the value is neither.
        """
        if isinstance(value, ReviewDecision):
            return value
        if isinstance(value, str) and value in {member.value for member in ReviewDecision}:
            return ReviewDecision(value)
        raise SEReviewAnswerInvalidVerdict(
            f"Invalid verdict: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in ReviewDecision) + ".",
        )

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: Optional[JsonValue]) -> List[ReviewFinding]:
        """Check that ``findings`` is a list of findings, validate each one, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``ReviewFinding`` or a dictionary that is one.

        Returns:
            List[ReviewFinding]: The findings.

        Raises:
            SEReviewAnswerInvalidFindings: If the value is no list of findings.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEReviewAnswerInvalidFindings(f"Invalid findings: {value!r}.", "Must be a list of findings.")
        findings: List[ReviewFinding] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, ReviewFinding):
                findings.append(item)
                continue
            if not isinstance(item, dict):
                raise SEReviewAnswerInvalidFindings(
                    f"Invalid findings: item {position} is {item!r}.",
                    "Each finding must be a dictionary of the finding's keys.",
                )
            try:
                findings.append(ReviewFinding.model_validate(item))
            except ValidationError as error:
                raise SEReviewAnswerInvalidFindings(
                    f"Invalid findings: item {position} is refused.",
                    "Fix that finding's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEReviewAnswerInvalidFindings(
                    f"Invalid findings: item {position} is refused. {error.cause}",
                    "Fix that finding's field.",
                ) from error
        return findings

    @model_validator(mode="after")
    def validate_verdict_and_findings(self) -> ReviewAnswer:  # noqa: N804
        """Check that the verdict agrees with the blocking findings.

        Returns:
            ReviewAnswer: The model, unchanged.

        Raises:
            SEReviewAnswerVerdictMismatch: If an approval holds a blocking finding, or changes hold none.
        """
        if self.verdict is ReviewDecision.APPROVE and self.blocking:
            raise SEReviewAnswerVerdictMismatch(
                "Invalid verdict: 'approve' with a blocking finding.",
                "Ask for changes, or make the finding a follow-up.",
            )
        if self.verdict is ReviewDecision.CHANGES and not self.blocking:
            raise SEReviewAnswerVerdictMismatch(
                "Invalid verdict: 'changes' with no blocking finding.",
                "Name the blocking finding, or approve.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def blocking(self) -> List[ReviewFinding]:
        """Give the blocking findings.

        Returns:
            List[ReviewFinding]: The blocking findings, in order.
        """
        return [finding for finding in self.findings if finding.blocking]

    @property
    def follow_ups(self) -> List[ReviewFinding]:
        """Give the follow-up findings.

        Returns:
            List[ReviewFinding]: The follow-up findings, in order.
        """
        return [finding for finding in self.findings if not finding.blocking]
