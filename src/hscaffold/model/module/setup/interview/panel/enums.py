from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FacilitationTechnique(StrEnum):
    """A technique that facilitates the interview beside the roles of the panel.

    Attributes:
        ADVANCED_ELICITATION: Methods that draw out what the person has not said yet.
        BRAINSTORMING: Ideas generated before they are judged.
        PRFAQ: A press release and its questions, written for the finished product.
        PROBE: Probes of edge cases and prohibitions.
    """

    ADVANCED_ELICITATION = "advanced-elicitation"
    BRAINSTORMING = "brainstorming"
    PRFAQ = "prfaq"
    PROBE = "probe"


@unique
class PanelRole(StrEnum):
    """A role of the panel of agents that proposes questions.

    Attributes:
        ANALYST: The business analyst.
        ARCHITECT: The architect.
        PRODUCT_MANAGER: The product manager.
        PRODUCT_OWNER: The product owner.
        UX_DESIGNER: The user experience designer.
    """

    ANALYST = "analyst"
    ARCHITECT = "architect"
    PRODUCT_MANAGER = "product-manager"
    PRODUCT_OWNER = "product-owner"
    UX_DESIGNER = "ux-designer"
