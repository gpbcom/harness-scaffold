from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.team.approver.exception import (
    SEInvalidTeamApproversException,
    SETeamApproversInvalidPlan,
    SETeamApproversInvalidPush,
    SETeamApproversInvalidRelease,
)
from hscaffold.model.core.config.team.step.step import ApprovalStep


class TeamApprovers(HarnessSection):
    """The ``team.approvers`` section of harness.yaml, which says which roles approve each kind of step.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``team.approvers``.
        ERRORS (ClassVar[Dict[str, Type[SEInvalidTeamApproversException]]]): The exception of each key.
        plan (List[str]): The roles that approve a plan.
        push (List[str]): The roles that approve a push.
        release (List[str]): The roles that approve a release.
    """

    SECTION: ClassVar[str] = "team.approvers"
    ERRORS: ClassVar[Dict[str, Type[SEInvalidTeamApproversException]]] = {
        "plan": SETeamApproversInvalidPlan,
        "push": SETeamApproversInvalidPush,
        "release": SETeamApproversInvalidRelease,
    }

    plan: List[str] = Field(description="The roles that approve a plan.")
    push: List[str] = Field(description="The roles that approve a push.")
    release: List[str] = Field(description="The roles that approve a release.")

    @field_validator("plan", "push", "release", mode="before")
    def validate_roles(cls, value: JsonValue, info: ValidationInfo) -> JsonValue:
        """Check the roles that approve one kind of step, and strip each name.

        Args:
            value (JsonValue): The raw roles.
            info (ValidationInfo): The field being validated.

        Returns:
            JsonValue: The stripped role names.

        Raises:
            SETeamApproversInvalidPlan: If ``plan`` is not a non-empty list of distinct role names.
            SETeamApproversInvalidPush: If ``push`` is not a non-empty list of distinct role names.
            SETeamApproversInvalidRelease: If ``release`` is not a non-empty list of distinct role names.
        """
        kind = str(info.field_name)
        if isinstance(value, list) and value and all(isinstance(item, str) and item.strip() for item in value):
            roles: List[JsonValue] = [str(item).strip() for item in value]
            if len(set(roles)) == len(roles):
                return roles
        raise cls.ERRORS[kind](
            f"Invalid {kind}: {value!r}.",
            "Give at least one role name, each once.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def by_kind(self) -> List[ApprovalStep]:
        """List the approving roles by kind of step.

        Returns:
            List[ApprovalStep]: The roles of ``plan``, ``push`` and ``release``, in that order.
        """
        return [
            ApprovalStep(kind="plan", roles=self.plan),
            ApprovalStep(kind="push", roles=self.push),
            ApprovalStep(kind="release", roles=self.release),
        ]
