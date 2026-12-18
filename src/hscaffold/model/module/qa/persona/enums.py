from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PersonaKind(StrEnum):
    """Kind of a persona, by how directly it uses the product.

    Attributes:
        DIRECT: The persona uses the product itself.
        INDIRECT: The persona is affected by the product without using it.
    """

    DIRECT = "direct"
    INDIRECT = "indirect"


@unique
class PersonaPriority(StrEnum):
    """Priority of a persona in the rollout of the fleet.

    Attributes:
        PILOT: The persona is part of the pilot.
        WAVE2: The persona comes in the second wave.
        LATER: The persona comes later.
    """

    PILOT = "pilot"
    WAVE2 = "wave2"
    LATER = "later"


@unique
class PersonaSkill(StrEnum):
    """Skill of a persona with the product.

    Attributes:
        NOVICE: The persona is new to the product.
        INTERMEDIATE: The persona knows the product's main flows.
        EXPERT: The persona knows the product in depth.
    """

    NOVICE = "novice"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"


@unique
class PersonaStatus(StrEnum):
    """Status of a persona in its life cycle.

    Attributes:
        DRAFT: The persona is drawn but not approved.
        APPROVED: The persona is approved and played.
        RETIRED: The persona is no longer played.
    """

    DRAFT = "draft"
    APPROVED = "approved"
    RETIRED = "retired"
