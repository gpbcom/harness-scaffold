from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.watch.classification.enums import ClassifierReason, ClassifierVerdict
from hscaffold.model.module.board.watch.classification.exception import (
    SECommentClassificationInvalidReason,
    SECommentClassificationInvalidVerdict,
    SECommentClassificationReasonMismatch,
)


class CommentClassification(BaseModel):
    """The typed answer of the classifier for one comment (UC-F6-08, BR-F6-08, REQ-T06-20).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        verdict (ClassifierVerdict): Whether the comment asks for a simple change.
        reason (ClassifierReason): Why it has this verdict.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    verdict: ClassifierVerdict = Field(description="Whether the comment asks for a simple change.")
    reason: ClassifierReason = Field(description="Why it has this verdict.")

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> ClassifierVerdict:
        """Check that ``verdict`` is the value of a ``ClassifierVerdict``, once stripped.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClassifierVerdict: The member.

        Raises:
            SECommentClassificationInvalidVerdict: If the value is refused.
        """
        allowed = [member.value for member in ClassifierVerdict]
        if isinstance(value, str) and value.strip() in allowed:
            return ClassifierVerdict(value.strip())
        raise SECommentClassificationInvalidVerdict(
            f"Invalid verdict: {value!r}.", f"Must be one of {', '.join(allowed)}."
        )

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> ClassifierReason:
        """Check that ``reason`` is the value of a ``ClassifierReason``, once stripped.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClassifierReason: The member.

        Raises:
            SECommentClassificationInvalidReason: If the value is refused.
        """
        allowed = [member.value for member in ClassifierReason]
        if isinstance(value, str) and value.strip() in allowed:
            return ClassifierReason(value.strip())
        raise SECommentClassificationInvalidReason(
            f"Invalid reason: {value!r}.", f"Must be one of {', '.join(allowed)}."
        )

    @model_validator(mode="after")
    def validate_consistency(self) -> CommentClassification:  # noqa: N804
        """Check that only a simple verdict has the reason ``one-change``, and that it always has it.

        Returns:
            CommentClassification: The model.

        Raises:
            SECommentClassificationReasonMismatch: If the reason does not fit the verdict.
        """
        simple = self.verdict is ClassifierVerdict.SIMPLE
        if simple != (self.reason is ClassifierReason.ONE_CHANGE):
            raise SECommentClassificationReasonMismatch(
                f"Invalid reason of the verdict {self.verdict.value}: {self.reason.value!r}.",
                f"Must be {ClassifierReason.ONE_CHANGE.value} for a simple verdict and only for it.",
            )
        return self
