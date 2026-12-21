from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.decision.exception import (
    SEReviewDecisionInvalidDecidedBy,
    SEReviewDecisionInvalidEditedStatement,
    SEReviewDecisionInvalidId,
    SEReviewDecisionInvalidStatement,
    SEReviewDecisionInvalidStatus,
)
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class ReviewDecision(BaseModel):
    """What the person decided about one rule during the review (UC-F2-06, BR-F2-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        ID_PATTERN (ClassVar[str]): The pattern an id matches in full.
        EDITED_STATEMENT_LENGTH_MAX (ClassVar[int]): The most characters an edited statement holds.
        id (str): The id of the rule, ``AR-`` and two digits or more.
        statement (str): The statement of the rule as extracted, without any secret.
        status (DecisionStatus): What the person decided.
        edited_statement (Optional[str]): The statement the person wrote, set exactly when the status is edited.
        decided_by (Optional[str]): Who decided the rule.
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

    ID_PATTERN: ClassVar[str] = r"AR-\d{2,}"
    EDITED_STATEMENT_LENGTH_MAX: ClassVar[int] = 200

    id: str = Field(description="The id of the rule, AR- and two digits or more.")
    statement: str = Field(description="The statement of the rule as extracted, without any secret.")
    status: DecisionStatus = Field(description="What the person decided.")
    edited_statement: Optional[str] = Field(default=None, description="The statement the person wrote.")
    decided_by: Optional[str] = Field(default=None, description="Who decided the rule.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches ``ID_PATTERN`` in full.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The id.

        Raises:
            SEReviewDecisionInvalidId: If the value is no string or does not match the pattern.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.ID_PATTERN, value):
            raise SEReviewDecisionInvalidId(f"Invalid id: {value!r}.", f"Must match {cls.ID_PATTERN}.")
        return value

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> str:
        """Check that ``statement`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped statement.

        Raises:
            SEReviewDecisionInvalidStatement: If the value is no string, is empty or holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewDecisionInvalidStatement(f"Invalid statement: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SEReviewDecisionInvalidStatement(
                "Invalid statement: it holds a secret.", "Remove the secret from the statement."
            )
        return text

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> DecisionStatus:
        """Check that ``status`` is a decision status or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DecisionStatus: The status.

        Raises:
            SEReviewDecisionInvalidStatus: If the value is no decision status.
        """
        if isinstance(value, DecisionStatus):
            return value
        allowed = [status.value for status in DecisionStatus]
        if isinstance(value, str) and value.strip() in allowed:
            return DecisionStatus(value.strip())
        raise SEReviewDecisionInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("edited_statement", mode="before")
    def validate_edited_statement(cls, value: JsonValue) -> Optional[str]:
        """Check that ``edited-statement`` is a short non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped statement.

        Raises:
            SEReviewDecisionInvalidEditedStatement: If the value is no string, is empty, is too long or holds a
                secret.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReviewDecisionInvalidEditedStatement(
                f"Invalid edited-statement: {value!r}.", "Must be a non-empty string or None."
            )
        text = value.strip()
        if len(text) > cls.EDITED_STATEMENT_LENGTH_MAX:
            raise SEReviewDecisionInvalidEditedStatement(
                f"Invalid edited-statement: {len(text)} characters.",
                f"Must be at most {cls.EDITED_STATEMENT_LENGTH_MAX} characters.",
            )
        if SecretText().holds_secret(text):
            raise SEReviewDecisionInvalidEditedStatement(
                "Invalid edited-statement: it holds a secret.", "Remove the secret from the statement."
            )
        return text

    @field_validator("decided_by", mode="before")
    def validate_decided_by(cls, value: JsonValue) -> Optional[str]:
        """Check that ``decided-by`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEReviewDecisionInvalidDecidedBy: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReviewDecisionInvalidDecidedBy(
                f"Invalid decided-by: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_decision(self) -> ReviewDecision:  # noqa: N804
        """Check that ``edited-statement`` is set exactly when ``status`` is edited.

        Returns:
            ReviewDecision: The decision, unchanged.

        Raises:
            SEReviewDecisionInvalidEditedStatement: If an edited decision has no edited-statement, or another one
                has one.
        """
        edited = self.status == DecisionStatus.EDITED
        if edited and self.edited_statement is None:
            raise SEReviewDecisionInvalidEditedStatement(
                "Invalid edited-statement: an edited decision has none.", "Add the edited-statement."
            )
        if not edited and self.edited_statement is not None:
            raise SEReviewDecisionInvalidEditedStatement(
                f"Invalid edited-statement: the status is {self.status.value}.",
                "Remove the edited-statement or set the status to edited.",
            )
        return self
