from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.team.step.exception import SEApprovalStepInvalidKind, SEApprovalStepInvalidRoles


class ApprovalStep(BaseModel):
    """One kind of step that needs an approval, with the roles that approve it.

    Attributes:
        KINDS (ClassVar[Tuple[str, ...]]): The kinds of step.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        kind (str): ``plan``, ``push`` or ``release``.
        roles (List[str]): The roles that approve the step.
    """

    KINDS: ClassVar[Tuple[str, ...]] = ("plan", "push", "release")

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: str = Field(description="The kind of step.")
    roles: List[str] = Field(description="The roles that approve the step.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> str:
        """Check that ``kind`` is one of ``KINDS`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped kind.

        Raises:
            SEApprovalStepInvalidKind: If the value is none of ``KINDS``.
        """
        if isinstance(value, str) and value.strip() in cls.KINDS:
            return value.strip()
        raise SEApprovalStepInvalidKind(
            f"Invalid kind: {value!r}.",  # noqa: E501
            f"Must be one of {', '.join(cls.KINDS)}.",
        )

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: JsonValue) -> List[str]:
        """Check that ``roles`` is a list of non-empty role names and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped role names.

        Raises:
            SEApprovalStepInvalidRoles: If the value is no such list.
        """
        if isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value):
            return [str(item).strip() for item in value]
        raise SEApprovalStepInvalidRoles(
            f"Invalid roles: {value!r}.",  # noqa: E501
            "Must be a list of non-empty role names.",
        )
