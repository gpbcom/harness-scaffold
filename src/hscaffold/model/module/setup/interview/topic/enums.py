from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PageKind(StrEnum):
    """The kinds of specification page that a topic can become.

    Attributes:
        CAPABILITY (str): A capability page.
        DECISION (str): A decision page.
        DESIGN (str): A design page.
        ITEM (str): An item page.
        NON_FUNCTIONAL (str): A non-functional page.
        PERSONA (str): A persona page.
        REQUIREMENT (str): A requirement page.
        RULE (str): A business rule page.
        VISION (str): A vision page.
    """

    CAPABILITY = "capability"
    DECISION = "decision"
    DESIGN = "design"
    ITEM = "item"
    NON_FUNCTIONAL = "non-functional"
    PERSONA = "persona"
    REQUIREMENT = "requirement"
    RULE = "rule"
    VISION = "vision"


@unique
class TopicGroup(StrEnum):
    """The groups of technical topics.

    Attributes:
        AI (str): Artificial intelligence.
        ARCHITECTURE (str): Architecture.
        CONVENTIONS (str): Conventions.
        DATA (str): Data.
        FRONT_END (str): The front end.
        HARNESS (str): The harness.
        INTERFACES (str): Interfaces.
        OPERATIONS (str): Operations.
        QUALITY (str): Quality.
        SECURITY (str): Security.
    """

    AI = "ai"
    ARCHITECTURE = "architecture"
    CONVENTIONS = "conventions"
    DATA = "data"
    FRONT_END = "front-end"
    HARNESS = "harness"
    INTERFACES = "interfaces"
    OPERATIONS = "operations"
    QUALITY = "quality"
    SECURITY = "security"


@unique
class TopicPart(StrEnum):
    """The two parts of the question catalogue.

    Attributes:
        FUNCTIONAL (str): The functional topics, ``FT-nn``.
        TECHNICAL (str): The technical topics, ``TT-nn``.
    """

    FUNCTIONAL = "functional"
    TECHNICAL = "technical"
