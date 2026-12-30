from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ShapingInputKind(StrEnum):
    """Kind of input that shaped the agent of a step.

    Attributes:
        AGENT_PACK: An agent pack.
        CATALOGUE: A catalogue.
        OVERRIDE: An override file.
        PERSONAL_VARIANT: A personal variant file.
        WORKFLOW_PACK: A workflow pack.
    """

    AGENT_PACK = "agent-pack"
    CATALOGUE = "catalogue"
    OVERRIDE = "override"
    PERSONAL_VARIANT = "personal-variant"
    WORKFLOW_PACK = "workflow-pack"
