from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class Criterion(NamedTuple):
    """One criterion the head-to-head scores.

    Attributes:
        id (str): The kebab-case name of the criterion, unique, equal to its measure.
        title (str): The title written in the result.
        measure (str): The measure or the check that scores it.
        better (str): Which value wins, ``higher`` or ``lower``.
        next_step (str): The next step written beside the criterion when it is a gap.
        nobody_wins (bool): Whether no contender wins it today.
    """

    id: str
    title: str
    measure: str
    better: str
    next_step: str
    nobody_wins: bool
