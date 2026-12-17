from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.protection.exception import (
    SEBranchProtectionInvalidBranch,
    SEBranchProtectionInvalidForcePushAllowed,
    SEBranchProtectionInvalidNotes,
    SEBranchProtectionInvalidRequiredApprovals,
    SEBranchProtectionInvalidRequiredChecks,
    SEBranchProtectionInvalidSignedCommits,
)


class BranchProtection(BaseModel):
    """The protection of one branch on a Git host.

    Attributes:
        REQUIRED_APPROVALS_MIN (int): The least number of required approvals.
        branch (str): The protected branch.
        required_checks (List[str]): The checks that must pass before a merge.
        required_approvals (int): The approvals required before a merge.
        force_push_allowed (bool): Whether a force push is allowed.
        signed_commits (bool): Whether commits must be signed.
        notes (List[str]): What the host could not apply, for the person.
    """

    REQUIRED_APPROVALS_MIN: ClassVar[int] = 0

    model_config = ConfigDict(extra="forbid", frozen=True)

    branch: str = Field(description="The protected branch.")
    required_checks: List[str] = Field(default_factory=list, description="The checks that must pass before a merge.")
    required_approvals: int = Field(default=0, description="The approvals required before a merge.")
    force_push_allowed: bool = Field(default=False, description="Whether a force push is allowed.")
    signed_commits: bool = Field(default=False, description="Whether commits must be signed.")
    notes: List[str] = Field(default_factory=list, description="What the host could not apply, for the person.")

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: JsonValue) -> str:
        """Check that the branch is a non-empty string.

        Args:
            value (JsonValue): The raw branch.

        Returns:
            str: The stripped branch.

        Raises:
            SEBranchProtectionInvalidBranch: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEBranchProtectionInvalidBranch(
                f"Invalid branch: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("required_checks", mode="before")
    def validate_required_checks(cls, value: JsonValue) -> List[str]:
        """Check that the required checks are non-empty strings.

        Args:
            value (JsonValue): The raw required checks.

        Returns:
            List[str]: The stripped required checks, or an empty list for ``None``.

        Raises:
            SEBranchProtectionInvalidRequiredChecks: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEBranchProtectionInvalidRequiredChecks(
                f"Invalid required_checks: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("required_approvals", mode="before")
    def validate_required_approvals(cls, value: JsonValue) -> int:
        """Check that the required approvals are an integer of at least the minimum.

        Args:
            value (JsonValue): The raw number of approvals.

        Returns:
            int: The number of approvals, or ``0`` for ``None``.

        Raises:
            SEBranchProtectionInvalidRequiredApprovals: If the value is not an integer of at least the minimum.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.REQUIRED_APPROVALS_MIN:
            raise SEBranchProtectionInvalidRequiredApprovals(
                f"Invalid required_approvals: {value!r}.",
                f"Must be an integer of at least {cls.REQUIRED_APPROVALS_MIN}.",
            )
        return value

    @field_validator("force_push_allowed", mode="before")
    def validate_force_push_allowed(cls, value: JsonValue) -> bool:
        """Check that the force push allowed is a boolean.

        Args:
            value (JsonValue): The raw force push allowed.

        Returns:
            bool: The force push allowed, or ``False`` for ``None``.

        Raises:
            SEBranchProtectionInvalidForcePushAllowed: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEBranchProtectionInvalidForcePushAllowed(
                f"Invalid force_push_allowed: {value!r}.",
                "Must be true or false.",
            )
        return value

    @field_validator("signed_commits", mode="before")
    def validate_signed_commits(cls, value: JsonValue) -> bool:
        """Check that the signed commits is a boolean.

        Args:
            value (JsonValue): The raw signed commits.

        Returns:
            bool: The signed commits, or ``False`` for ``None``.

        Raises:
            SEBranchProtectionInvalidSignedCommits: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEBranchProtectionInvalidSignedCommits(
                f"Invalid signed_commits: {value!r}.",
                "Must be true or false.",
            )
        return value

    @field_validator("notes", mode="before")
    def validate_notes(cls, value: JsonValue) -> List[str]:
        """Check that the notes are non-empty strings.

        Args:
            value (JsonValue): The raw notes.

        Returns:
            List[str]: The stripped notes, or an empty list for ``None``.

        Raises:
            SEBranchProtectionInvalidNotes: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEBranchProtectionInvalidNotes(
                f"Invalid notes: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]
