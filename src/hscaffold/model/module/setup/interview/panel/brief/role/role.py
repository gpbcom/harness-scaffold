from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.brief.role.exception import (
    SEPanelRoleBriefsInvalidBrief,
)
from hscaffold.model.module.setup.interview.panel.enums import PanelRole


class PanelRoleBriefs(InterviewModel):
    """The brief each role agent of the panel is given.

    Attributes:
        analyst (str): The brief of the business analyst.
        architect (str): The brief of the architect.
        product_manager (str): The brief of the product manager.
        product_owner (str): The brief of the product owner.
        ux_designer (str): The brief of the user experience designer.
    """

    analyst: str = Field(description="The brief of the business analyst.")
    architect: str = Field(description="The brief of the architect.")
    product_manager: str = Field(description="The brief of the product manager.")
    product_owner: str = Field(description="The brief of the product owner.")
    ux_designer: str = Field(description="The brief of the user experience designer.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("analyst", "architect", "product_manager", "product_owner", "ux_designer", mode="before")
    def validate_brief(cls, value: JsonValue) -> str:
        """Check that a brief is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw brief.

        Returns:
            str: The stripped brief.

        Raises:
            SEPanelRoleBriefsInvalidBrief: If it is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPanelRoleBriefsInvalidBrief(
            f"Invalid brief: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    def brief_for_role(self, role: PanelRole) -> str:
        """Give the brief of one role.

        Args:
            role (PanelRole): The role.

        Returns:
            str: The brief.
        """
        match role:
            case PanelRole.ANALYST:
                return self.analyst
            case PanelRole.ARCHITECT:
                return self.architect
            case PanelRole.PRODUCT_MANAGER:
                return self.product_manager
            case PanelRole.PRODUCT_OWNER:
                return self.product_owner
            case PanelRole.UX_DESIGNER:
                return self.ux_designer
