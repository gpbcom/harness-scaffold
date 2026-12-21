from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.review.outcome.exception import (
    SEReviewOutcomeInvalidAccepted,
    SEReviewOutcomeInvalidCancelled,
    SEReviewOutcomeInvalidRules,
    SEReviewOutcomeInvalidWaitingItems,
)
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule


class ReviewOutcome(BaseModel):
    """What the review of the proposed rules ended with (UC-F2-06, BR-F2-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        WAITING_ITEMS_MIN (ClassVar[int]): The fewest rules that can be waiting.
        rules (List[ExtractedRule]): Every rule after the review, with its status.
        accepted (List[ExtractedRule]): The rules to install.
        waiting_items (int): The rules with no decision, or kept out by an unresolved conflict.
        cancelled (bool): Whether the person left the review.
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

    WAITING_ITEMS_MIN: ClassVar[int] = 0

    rules: List[ExtractedRule] = Field(default_factory=list, description="Every rule after the review.")
    accepted: List[ExtractedRule] = Field(default_factory=list, description="The rules to install.")
    waiting_items: int = Field(default=0, description="The rules with no decision, or kept out by a conflict.")
    cancelled: bool = Field(default=False, description="Whether the person left the review.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> JsonValue:
        """Check that ``rules`` is a list of rules, and default ``None`` to an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEReviewOutcomeInvalidRules: If the value is no list or an item is no rule.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or any(not isinstance(item, (dict, ExtractedRule)) for item in value):
            raise SEReviewOutcomeInvalidRules(f"Invalid rules: {value!r}.", "Must be a list of rules.")
        return list(value)

    @field_validator("accepted", mode="before")
    def validate_accepted(cls, value: JsonValue) -> JsonValue:
        """Check that ``accepted`` is a list of rules, and default ``None`` to an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEReviewOutcomeInvalidAccepted: If the value is no list or an item is no rule.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or any(not isinstance(item, (dict, ExtractedRule)) for item in value):
            raise SEReviewOutcomeInvalidAccepted(f"Invalid accepted: {value!r}.", "Must be a list of rules.")
        return list(value)

    @field_validator("waiting_items", mode="before")
    def validate_waiting_items(cls, value: JsonValue) -> int:
        """Check that ``waiting-items`` is a count of at least ``WAITING_ITEMS_MIN``, and default ``None`` to it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEReviewOutcomeInvalidWaitingItems: If the value is no integer or is below the minimum.
        """
        if value is None:
            return cls.WAITING_ITEMS_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.WAITING_ITEMS_MIN:
            raise SEReviewOutcomeInvalidWaitingItems(
                f"Invalid waiting-items: {value!r}.", f"Must be an integer of at least {cls.WAITING_ITEMS_MIN}."
            )
        return value

    @field_validator("cancelled", mode="before")
    def validate_cancelled(cls, value: JsonValue) -> bool:
        """Check that ``cancelled`` is a boolean, and default ``None`` to ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEReviewOutcomeInvalidCancelled: If the value is no boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEReviewOutcomeInvalidCancelled(f"Invalid cancelled: {value!r}.", "Must be true or false.")
        return value

    @model_validator(mode="after")
    def validate_outcome(self) -> ReviewOutcome:  # noqa: N804
        """Check that every accepted rule is confirmed or edited and is among the rules.

        Returns:
            ReviewOutcome: The outcome, unchanged.

        Raises:
            SEReviewOutcomeInvalidAccepted: If an accepted rule is neither confirmed nor edited, or is not among
                the rules.
        """
        ids = {rule.id for rule in self.rules}
        installable = (ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED)
        for rule in self.accepted:
            if rule.status not in installable:
                raise SEReviewOutcomeInvalidAccepted(
                    f"Invalid accepted: {rule.id} is {rule.status.value}.", "Accept only confirmed or edited rules."
                )
            if rule.id not in ids:
                raise SEReviewOutcomeInvalidAccepted(
                    f"Invalid accepted: {rule.id} is not among the rules.", "Accept only rules of the review."
                )
        return self
