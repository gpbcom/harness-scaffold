from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation, BranchReason, BranchVerdictKind
from hscaffold.model.module.board.branch.verdict.exception import (
    SEBranchVerdictActionMismatch,
    SEBranchVerdictInvalidAction,
    SEBranchVerdictInvalidBase,
    SEBranchVerdictInvalidBranch,
    SEBranchVerdictInvalidLocation,
    SEBranchVerdictInvalidReason,
    SEBranchVerdictInvalidTicket,
    SEBranchVerdictInvalidVerdict,
    SEBranchVerdictInvalidWorktree,
)


class BranchVerdict(BaseModel):
    """The verdict the engine gives one branch against the base branch (E-F6-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        TICKET_PATTERN (ClassVar[str]): The shape of a ticket id, as ``T6.03``.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        ALLOWED_ACTIONS (ClassVar[Dict[BranchVerdictKind, List[BranchAction]]]): The actions each verdict allows.
        branch (str): The local or remote branch name.
        location (BranchLocation): Where the branch exists.
        verdict (BranchVerdictKind): The verdict.
        reason (BranchReason): Why the branch has that verdict.
        base (str): The branch judged against.
        worktree (Optional[Path]): The worktree to remove with the branch, if any.
        ticket (Optional[str]): The ticket the branch belongs to, if any.
        action (BranchAction): What ``prune`` does to the branch.

    Notes:
        - **A kept or live branch is never given the action delete**: the model refuses it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    REQUIRED: ClassVar[List[str]] = ["branch", "location", "verdict", "reason", "base", "action"]
    ALLOWED_ACTIONS: ClassVar[Dict[BranchVerdictKind, List[BranchAction]]] = {
        BranchVerdictKind.KEEP: [BranchAction.NONE],
        BranchVerdictKind.MERGED: [BranchAction.DELETE],
        BranchVerdictKind.ABANDONED: [BranchAction.DELETE],
        BranchVerdictKind.LIVE: [BranchAction.REBASE, BranchAction.NONE],
    }

    branch: str = Field(description="The local or remote branch name.")
    location: BranchLocation = Field(description="Where the branch exists.")
    verdict: BranchVerdictKind = Field(description="The verdict.")
    reason: BranchReason = Field(description="Why the branch has that verdict.")
    base: str = Field(description="The branch judged against.")
    worktree: Optional[Path] = Field(default=None, description="The worktree to remove with the branch, if any.")
    ticket: Optional[str] = Field(default=None, description="The ticket the branch belongs to, as T6.03, if any.")
    action: BranchAction = Field(description="What prune does to the branch.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        return {**{name: None for name in cls.REQUIRED}, **data}

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: JsonValue) -> str:
        """Check that ``branch`` is a branch name with allowed characters and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped branch name.

        Raises:
            SEBranchVerdictInvalidBranch: If the value is no string, is empty or holds a forbidden character.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not BranchVerdict.accepts(text):
            raise SEBranchVerdictInvalidBranch(
                f"Invalid branch: {value!r}.",
                "Must be a branch name with no space, no control character and none of ~ ^ : ? * [ or a backslash.",
            )
        return text

    @field_validator("location", mode="before")
    def validate_location(cls, value: JsonValue) -> BranchLocation:
        """Check that ``location`` is a ``BranchLocation`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BranchLocation: The location.

        Raises:
            SEBranchVerdictInvalidLocation: If the value is neither a ``BranchLocation`` nor one of its values.
        """
        if isinstance(value, BranchLocation):
            return value
        if isinstance(value, str) and value in {member.value for member in BranchLocation}:
            return BranchLocation(value)
        raise SEBranchVerdictInvalidLocation(
            f"Invalid location: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in BranchLocation)}.",
        )

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> BranchVerdictKind:
        """Check that ``verdict`` is a ``BranchVerdictKind`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BranchVerdictKind: The verdict.

        Raises:
            SEBranchVerdictInvalidVerdict: If the value is neither a ``BranchVerdictKind`` nor one of its values.
        """
        if isinstance(value, BranchVerdictKind):
            return value
        if isinstance(value, str) and value in {member.value for member in BranchVerdictKind}:
            return BranchVerdictKind(value)
        raise SEBranchVerdictInvalidVerdict(
            f"Invalid verdict: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in BranchVerdictKind)}.",
        )

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> BranchReason:
        """Check that ``reason`` is a ``BranchReason`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BranchReason: The reason.

        Raises:
            SEBranchVerdictInvalidReason: If the value is neither a ``BranchReason`` nor one of its values.
        """
        if isinstance(value, BranchReason):
            return value
        if isinstance(value, str) and value in {member.value for member in BranchReason}:
            return BranchReason(value)
        raise SEBranchVerdictInvalidReason(
            f"Invalid reason: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in BranchReason)}.",
        )

    @field_validator("base", mode="before")
    def validate_base(cls, value: JsonValue) -> str:
        """Check that ``base`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBranchVerdictInvalidBase: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBranchVerdictInvalidBase(f"Invalid base: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("worktree", mode="before")
    def validate_worktree(cls, value: JsonValue) -> Optional[str]:
        """Check that ``worktree`` is a non-empty path, ``None`` giving ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The path as text for Pydantic to turn into a ``Path``, or ``None``.

        Raises:
            SEBranchVerdictInvalidWorktree: If the value is neither a path nor a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, Path):
            return str(value)
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEBranchVerdictInvalidWorktree(f"Invalid worktree: {value!r}.", "Must be a non-empty path.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> Optional[str]:
        """Check that ``ticket`` matches ``TICKET_PATTERN``, ``None`` giving ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped ticket id, or ``None``.

        Raises:
            SEBranchVerdictInvalidTicket: If the value is no string or does not match.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_PATTERN, text):
            raise SEBranchVerdictInvalidTicket(
                f"Invalid ticket: {value!r}.", "Must be T, a number, a dot and two digits."
            )
        return text

    @field_validator("action", mode="before")
    def validate_action(cls, value: JsonValue) -> BranchAction:
        """Check that ``action`` is a ``BranchAction`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BranchAction: The action.

        Raises:
            SEBranchVerdictInvalidAction: If the value is neither a ``BranchAction`` nor one of its values.
        """
        if isinstance(value, BranchAction):
            return value
        if isinstance(value, str) and value in {member.value for member in BranchAction}:
            return BranchAction(value)
        raise SEBranchVerdictInvalidAction(
            f"Invalid action: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in BranchAction)}.",
        )

    @model_validator(mode="after")
    def validate_action_for_verdict(self) -> BranchVerdict:  # noqa: N804
        """Check that the action fits the verdict.

        Returns:
            BranchVerdict: The model.

        Raises:
            SEBranchVerdictActionMismatch: If the verdict does not allow the action.
        """
        if self.action not in BranchVerdict.ALLOWED_ACTIONS[self.verdict]:
            raise SEBranchVerdictActionMismatch(
                f"Invalid action: {self.action.value!r} for the verdict {self.verdict.value!r}.",
                "Use none for keep, delete for merged and abandoned, and rebase or none for live.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def accepts(name: str) -> bool:
        """Tell whether a branch name holds only allowed characters.

        Args:
            name (str): The branch name.

        Returns:
            bool: ``True`` when the name is not empty, is printable, has no whitespace, no ``..``, none of the
            forbidden characters, starts and ends with none of the forbidden affixes of ``GitConfig``.
        """
        if not name or ".." in name or not name.isprintable():
            return False
        if any(character.isspace() or character in GitConfig.FORBIDDEN_CHARACTERS for character in name):
            return False
        return not (name.startswith(GitConfig.FORBIDDEN_STARTS) or name.endswith(GitConfig.FORBIDDEN_ENDS))
