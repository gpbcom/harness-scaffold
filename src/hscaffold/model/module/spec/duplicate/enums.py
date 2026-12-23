from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class DuplicateKind(StrEnum):
    """The kind of the two pages of a duplicate pair.

    Attributes:
        ENTITY: Two entity pages.
        PERSONA: Two persona pages.
    """

    ENTITY = "entity"
    PERSONA = "persona"


@unique
class DuplicateReason(StrEnum):
    """Why two pages look like one thing.

    Attributes:
        ALIAS: The name of one page is an alias of the other.
        FIELDS: The two pages share fields.
        NAME: The two pages have alike names.
        USE_CASES: The same use cases cite the two pages.
    """

    ALIAS = "alias"
    FIELDS = "fields"
    NAME = "name"
    USE_CASES = "use-cases"


@unique
class DuplicateStatus(StrEnum):
    """The state of a duplicate pair.

    Attributes:
        CLEARED: The two pages describe two things.
        CONFIRMED: The two pages describe one thing.
        POSSIBLE: The two pages may describe one thing, not judged yet.
    """

    CLEARED = "cleared"
    CONFIRMED = "confirmed"
    POSSIBLE = "possible"
