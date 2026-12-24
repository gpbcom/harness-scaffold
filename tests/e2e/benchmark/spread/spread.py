from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class MeasureSpread(NamedTuple):
    """How one measure that depends on a model spreads across the repeated runs.

    Attributes:
        contender (str): The contender measured.
        sample (str): The sample project.
        measure (str): The name of the measure.
        median (float): The median of the runs, which is the value scored.
        low (float): The lowest value of the runs.
        high (float): The highest value of the runs.
        runs (int): How many runs hold the measure.
    """

    contender: str
    sample: str
    measure: str
    median: float
    low: float
    high: float
    runs: int
