from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Tuple, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.exception import (
    SEClaimJudgementInvalidDecision,
    SEClaimJudgementInvalidOwner,
    SEClaimJudgementInvalidProof,
    SEClaimJudgementInvalidReason,
    SEClaimJudgementOwnerMismatch,
)
from hscaffold.model.engine.orchestrator.fix.proof.exception import SEInvalidClaimProofException
from hscaffold.model.engine.orchestrator.fix.proof.proof import ClaimProof


class ClaimJudgement(BaseModel):
    """What the engine does with one blocker claim (BR-F5-15).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        TASK_PATTERN (ClassVar[str]): The shape of a task identifier.
        OWNED (ClassVar[Tuple[ClaimDecision, ...]]): The decisions that give the file to a task.
        proof (ClaimProof): What the check of the claim showed.
        decision (ClaimDecision): What the engine does.
        owner (Optional[str]): The task the file goes to.
        reason (str): The sentences given back for a returned or stopping decision.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    TASK_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
    OWNED: ClassVar[Tuple[ClaimDecision, ...]] = (ClaimDecision.FIX, ClaimDecision.GIVE)

    proof: ClaimProof = Field(description="What the check of the claim showed.")
    decision: ClaimDecision = Field(description="What the engine does with the claim.")
    owner: Optional[str] = Field(default=None, description="The task the file goes to.")
    reason: str = Field(default="", description="The sentences given back for a returned or stopping decision.")

    @field_validator("proof", mode="before")
    def validate_proof(cls, value: Union[JsonValue, ClaimProof]) -> ClaimProof:
        """Check that ``proof`` is a proof or its mapping.

        Args:
            value (Union[JsonValue, ClaimProof]): The raw input.

        Returns:
            ClaimProof: The proof.

        Raises:
            SEClaimJudgementInvalidProof: If the value is no valid proof.
        """
        if isinstance(value, ClaimProof):
            return value
        try:
            return ClaimProof.model_validate(value)
        except (SEInvalidClaimProofException, ValidationError) as error:
            raise SEClaimJudgementInvalidProof(f"Invalid proof: {value!r}.", "Must be a claim proof.") from error

    @field_validator("decision", mode="before")
    def validate_decision(cls, value: JsonValue) -> ClaimDecision:
        """Check that ``decision`` is a decision or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClaimDecision: The decision.

        Raises:
            SEClaimJudgementInvalidDecision: If the value is no decision.
        """
        if not isinstance(value, str) or value not in [decision.value for decision in ClaimDecision]:
            raise SEClaimJudgementInvalidDecision(f"Invalid decision: {value!r}.", "Must be a claim decision.")
        return ClaimDecision(value)

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> Optional[str]:
        """Check that ``owner`` is a task identifier, or None.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped identifier, or None.

        Raises:
            SEClaimJudgementInvalidOwner: If the value is neither None nor a task identifier.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TASK_PATTERN, text):
            raise SEClaimJudgementInvalidOwner(f"Invalid owner: {value!r}.", "Must be a task identifier.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that ``reason`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped reason, or an empty string for None.

        Raises:
            SEClaimJudgementInvalidReason: If the value is neither None nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEClaimJudgementInvalidReason(f"Invalid reason: {value!r}.", "Must be a string.")
        return value.strip()

    @model_validator(mode="after")
    def validate_owner_decision(self) -> ClaimJudgement:  # noqa: N804
        """Check that ``owner`` is set exactly when the decision gives the file to a task.

        Returns:
            ClaimJudgement: The judgement itself.

        Raises:
            SEClaimJudgementOwnerMismatch: If an owned decision has no owner, or another has one.
        """
        if (self.owner is not None) != (self.decision in self.OWNED):
            raise SEClaimJudgementOwnerMismatch(
                f"Invalid owner: {self.owner!r}.", "Must be set exactly when the decision is fix or give."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def stops(self) -> bool:
        """Tell whether the decision stops the run.

        Returns:
            bool: True for the stop decisions.
        """
        return self.decision in (
            ClaimDecision.STOP_OUTSIDE,
            ClaimDecision.STOP_PLAN,
            ClaimDecision.STOP_REBUILD,
            ClaimDecision.STOP_UNOWNED,
        )
