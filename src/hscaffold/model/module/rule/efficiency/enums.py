from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class EfficiencySection(StrEnum):
    """Section of the efficiency report, declared in report order.

    Attributes:
        AT_A_GLANCE: The headline figures.
        TIME: Where the time went.
        TOKENS: Where the tokens went.
        REWORK: What was done again.
        GAPS: The gaps of the harness met.
        PERSON_LOAD: What the person had to do.
        LEVERS: The ranked levers.
        SOURCES: The sources of the figures.
    """

    AT_A_GLANCE = "at-a-glance"
    TIME = "time"
    TOKENS = "tokens"
    REWORK = "rework"
    GAPS = "gaps"
    PERSON_LOAD = "person-load"
    LEVERS = "levers"
    SOURCES = "sources"


@unique
class LeverPriority(StrEnum):
    """Priority of a lever of the efficiency report.

    Attributes:
        BEFORE_NEXT_PHASE: To do before the next phase starts.
        DURING_PHASE: To do during the next phase.
        WHEN_CONVENIENT: To do when convenient.
    """

    BEFORE_NEXT_PHASE = "before-next-phase"
    DURING_PHASE = "during-phase"
    WHEN_CONVENIENT = "when-convenient"
