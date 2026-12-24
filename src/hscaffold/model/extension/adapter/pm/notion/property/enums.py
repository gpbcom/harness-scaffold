from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class NotionPropertyKind(StrEnum):
    """Kind of a Notion property that the adapter sets.

    Attributes:
        MULTI_SELECT: Several options.
        PEOPLE: Users.
        RELATION: Links to other pages.
        SELECT: One option.
        STATUS: A status option.
        TITLE: The title of a page.
    """

    MULTI_SELECT = "multi-select"
    PEOPLE = "people"
    RELATION = "relation"
    SELECT = "select"
    STATUS = "status"
    TITLE = "title"
