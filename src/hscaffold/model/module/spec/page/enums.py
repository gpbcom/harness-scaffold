from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecPageVariant(StrEnum):
    """The variant of a page, when its kind has more than one template.

    Attributes:
        LIST: A list view.
    """

    LIST = "list"
