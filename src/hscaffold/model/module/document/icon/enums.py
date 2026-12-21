from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class DocumentIconGroup(StrEnum):
    """Group of the document icon list that one icon belongs to.

    Attributes:
        KIND: An icon naming a kind of document or item.
        NAVIGATION: An icon helping to move between documents.
        SECTION: An icon heading a section.
        STATE: An icon showing a state.
    """

    KIND = "kind"
    NAVIGATION = "navigation"
    SECTION = "section"
    STATE = "state"
