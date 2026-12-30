from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.claim.exception import SEInvalidBlockerClaimException
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.fix.proof.exception import (
    SEClaimProofInvalidClaim,
    SEClaimProofInvalidOutcome,
    SEClaimProofInvalidOutput,
    SEClaimProofInvalidTarget,
)


class ClaimProof(BaseModel):
    """What the check of one blocker claim showed (BR-F5-15).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        PATH_PATTERN (ClassVar[str]): The shape of a relative posix path: no leading slash, backslash, empty or
            ``..`` part.
        claim (BlockerClaim): The claim checked.
        outcome (ClaimOutcome): What the check showed.
        target (Optional[str]): The test target run.
        output (str): The output of the deciding run.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    PATH_PATTERN: ClassVar[str] = r"^(?!/)(?!.*\\)(?!(.*/)?\.\.(/|$))[^/]+(/[^/]+)*$"

    claim: BlockerClaim = Field(description="The claim checked.")
    outcome: ClaimOutcome = Field(description="What the check showed.")
    target: Optional[str] = Field(default=None, description="The test target run.")
    output: str = Field(default="", description="The output of the deciding run.")

    @field_validator("claim", mode="before")
    def validate_claim(cls, value: Union[JsonValue, BlockerClaim]) -> BlockerClaim:
        """Check that ``claim`` is a claim or its mapping.

        Args:
            value (Union[JsonValue, BlockerClaim]): The raw input.

        Returns:
            BlockerClaim: The claim.

        Raises:
            SEClaimProofInvalidClaim: If the value is no valid claim.
        """
        if isinstance(value, BlockerClaim):
            return value
        try:
            return BlockerClaim.model_validate(value)
        except (SEInvalidBlockerClaimException, ValidationError) as error:
            raise SEClaimProofInvalidClaim(f"Invalid claim: {value!r}.", "Must be a blocker claim.") from error

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> ClaimOutcome:
        """Check that ``outcome`` is an outcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClaimOutcome: The outcome.

        Raises:
            SEClaimProofInvalidOutcome: If the value is no outcome.
        """
        if not isinstance(value, str) or value not in [outcome.value for outcome in ClaimOutcome]:
            raise SEClaimProofInvalidOutcome(f"Invalid outcome: {value!r}.", "Must be a claim outcome.")
        return ClaimOutcome(value)

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> Optional[str]:
        """Check that ``target`` names a relative test path or node id, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name, or None for None or an empty string.

        Raises:
            SEClaimProofInvalidTarget: If the part before ``::`` is no relative posix path.
        """
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PATH_PATTERN, text.split("::", 1)[0]):
            raise SEClaimProofInvalidTarget(
                f"Invalid target: {value!r}.", "Must be a relative test path or a node id <path>::<name>."
            )
        return text

    @field_validator("output", mode="before")
    def validate_output(cls, value: JsonValue) -> str:
        """Check that ``output`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped output, or an empty string for None.

        Raises:
            SEClaimProofInvalidOutput: If the value is neither None nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEClaimProofInvalidOutput(f"Invalid output: {value!r}.", "Must be a string.")
        return value.strip()

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def proved(self) -> bool:
        """Tell whether the claim is proved.

        Returns:
            bool: True when proved on the tree or with its change.
        """
        return self.outcome in (ClaimOutcome.PROVED_ON_TREE, ClaimOutcome.PROVED_WITH_CHANGE)
