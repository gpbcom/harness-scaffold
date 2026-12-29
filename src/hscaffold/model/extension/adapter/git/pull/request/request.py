from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.enums import PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.pull.request.exception import (
    SEPullRequestInvalidAddress,
    SEPullRequestInvalidApprovals,
    SEPullRequestInvalidBase,
    SEPullRequestInvalidChecks,
    SEPullRequestInvalidDraft,
    SEPullRequestInvalidHead,
    SEPullRequestInvalidHeadCommit,
    SEPullRequestInvalidLabels,
    SEPullRequestInvalidMergeable,
    SEPullRequestInvalidNumber,
    SEPullRequestInvalidReviewState,
    SEPullRequestInvalidState,
)
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun


class PullRequest(BaseModel):
    """One pull request of a Git host, with its checks and approvals.

    Attributes:
        NUMBER_MIN (int): The least pull request number.
        number (int): The number of the pull request on the host.
        address (str): The address of the pull request.
        head (str): The branch the changes come from.
        base (str): The branch the changes go to.
        state (PullRequestState): The state of the pull request.
        draft (bool): Whether the pull request is a draft.
        labels (List[str]): The labels of the pull request.
        checks (List[CheckRun]): The checks of the pull request.
        approvals (List[Approval]): The approvals of the pull request.
        head_commit (Optional[str]): The last commit of the head branch.
        review_state (ReviewState): The review decision of the pull request.
        mergeable (Optional[bool]): Whether the host says it can merge, ``None`` when the host has not said.
    """

    NUMBER_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    number: int = Field(description="The number of the pull request on the host.")
    address: str = Field(description="The address of the pull request.")
    head: str = Field(description="The branch the changes come from.")
    base: str = Field(description="The branch the changes go to.")
    state: PullRequestState = Field(default=PullRequestState.OPEN, description="The state of the pull request.")
    draft: bool = Field(default=False, description="Whether the pull request is a draft.")
    labels: List[str] = Field(default_factory=list, description="The labels of the pull request.")
    checks: List[CheckRun] = Field(default_factory=list, description="The checks of the pull request.")
    approvals: List[Approval] = Field(default_factory=list, description="The approvals of the pull request.")
    head_commit: Optional[str] = Field(default=None, description="The last commit of the head branch.")
    review_state: ReviewState = Field(default=ReviewState.NONE, description="The review decision of the pull request.")
    mergeable: Optional[bool] = Field(default=None, description="Whether the host says it can merge.")

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that the number is an integer of at least the minimum.

        Args:
            value (JsonValue): The raw number.

        Returns:
            int: The number.

        Raises:
            SEPullRequestInvalidNumber: If the value is not an integer of at least ``NUMBER_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SEPullRequestInvalidNumber(
                f"Invalid number: {value!r}.",
                f"Must be an integer of at least {cls.NUMBER_MIN}.",
            )
        return value

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> str:
        """Check that the address is a non-empty string.

        Args:
            value (JsonValue): The raw address.

        Returns:
            str: The stripped address.

        Raises:
            SEPullRequestInvalidAddress: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPullRequestInvalidAddress(
                f"Invalid address: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("head", mode="before")
    def validate_head(cls, value: JsonValue) -> str:
        """Check that the head branch is a non-empty string.

        Args:
            value (JsonValue): The raw head.

        Returns:
            str: The stripped head.

        Raises:
            SEPullRequestInvalidHead: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPullRequestInvalidHead(
                f"Invalid head: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("base", mode="before")
    def validate_base(cls, value: JsonValue) -> str:
        """Check that the base branch is a non-empty string.

        Args:
            value (JsonValue): The raw base.

        Returns:
            str: The stripped base.

        Raises:
            SEPullRequestInvalidBase: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPullRequestInvalidBase(
                f"Invalid base: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> PullRequestState:
        """Check that the state is a ``PullRequestState`` or its string value.

        Args:
            value (JsonValue): The raw state.

        Returns:
            PullRequestState: The state, or ``OPEN`` for ``None``.

        Raises:
            SEPullRequestInvalidState: If the value is not a state.
        """
        if value is None:
            return PullRequestState.OPEN
        if isinstance(value, PullRequestState):
            return value
        if isinstance(value, str) and value in {state.value for state in PullRequestState}:
            return PullRequestState(value)
        raise SEPullRequestInvalidState(
            f"Invalid state: {value!r}.",
            f"Must be one of {', '.join(state.value for state in PullRequestState)}.",
        )

    @field_validator("draft", mode="before")
    def validate_draft(cls, value: JsonValue) -> bool:
        """Check that the draft flag is a boolean.

        Args:
            value (JsonValue): The raw draft flag.

        Returns:
            bool: The flag, or ``False`` for ``None``.

        Raises:
            SEPullRequestInvalidDraft: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEPullRequestInvalidDraft(
                f"Invalid draft: {value!r}.",
                "Must be True or False.",
            )
        return value

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> List[str]:
        """Check that the labels are non-empty strings.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            List[str]: The stripped labels, or an empty list for ``None``.

        Raises:
            SEPullRequestInvalidLabels: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEPullRequestInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: JsonValue) -> List[CheckRun]:
        """Check that the checks are ``CheckRun`` objects or dicts that make them.

        Args:
            value (JsonValue): The raw checks.

        Returns:
            List[CheckRun]: The checks, or an empty list for ``None``.

        Raises:
            SEPullRequestInvalidChecks: If the value is not a list of checks.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, (CheckRun, dict)) for item in value):
            raise SEPullRequestInvalidChecks(
                f"Invalid checks: {value!r}.",
                "Must be a list of CheckRun objects or dicts that make them.",
            )
        return [item if isinstance(item, CheckRun) else CheckRun.model_validate(item) for item in value]

    @field_validator("approvals", mode="before")
    def validate_approvals(cls, value: JsonValue) -> List[Approval]:
        """Check that the approvals are ``Approval`` objects or dicts that make them.

        Args:
            value (JsonValue): The raw approvals.

        Returns:
            List[Approval]: The approvals, or an empty list for ``None``.

        Raises:
            SEPullRequestInvalidApprovals: If the value is not a list of approvals.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, (Approval, dict)) for item in value):
            raise SEPullRequestInvalidApprovals(
                f"Invalid approvals: {value!r}.",
                "Must be a list of Approval objects or dicts that make them.",
            )
        return [item if isinstance(item, Approval) else Approval.model_validate(item) for item in value]

    @field_validator("head_commit", mode="before")
    def validate_head_commit(cls, value: JsonValue) -> Optional[str]:
        """Check that the head commit is a non-empty string.

        Args:
            value (JsonValue): The raw head commit.

        Returns:
            Optional[str]: The stripped head commit, or ``None``.

        Raises:
            SEPullRequestInvalidHeadCommit: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPullRequestInvalidHeadCommit(
                f"Invalid head_commit: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("review_state", mode="before")
    def validate_review_state(cls, value: JsonValue) -> ReviewState:
        """Check that the review state is a ``ReviewState`` or its string value.

        Args:
            value (JsonValue): The raw review state.

        Returns:
            ReviewState: The review state, or ``NONE`` for ``None``.

        Raises:
            SEPullRequestInvalidReviewState: If the value is not a review state.
        """
        if value is None:
            return ReviewState.NONE
        if isinstance(value, ReviewState):
            return value
        if isinstance(value, str) and value in {state.value for state in ReviewState}:
            return ReviewState(value)
        raise SEPullRequestInvalidReviewState(
            f"Invalid review_state: {value!r}.",
            f"Must be one of {', '.join(state.value for state in ReviewState)}.",
        )

    @field_validator("mergeable", mode="before")
    def validate_mergeable(cls, value: JsonValue) -> Optional[bool]:
        """Check that the mergeable flag is a boolean or unknown.

        Args:
            value (JsonValue): The raw mergeable flag.

        Returns:
            Optional[bool]: The flag, or ``None``.

        Raises:
            SEPullRequestInvalidMergeable: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return None
        if not isinstance(value, bool):
            raise SEPullRequestInvalidMergeable(
                f"Invalid mergeable: {value!r}.",
                "Must be True, False or None.",
            )
        return value
