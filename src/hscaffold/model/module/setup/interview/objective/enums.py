from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ObjectiveBand(StrEnum):
    """Band of an objective, in the order the bands are asked.

    Attributes:
        PASSABLE: The least the product must reach.
        GOOD: What the product should reach.
        EXCELLENT: What the product aims at.
    """

    PASSABLE = "passable"
    GOOD = "good"
    EXCELLENT = "excellent"
