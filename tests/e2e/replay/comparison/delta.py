from __future__ import annotations

# Standard library imports
from typing import NamedTuple

# First-party imports
from tests.e2e.benchmark.spread.spread import MeasureSpread


class MeasureDelta(NamedTuple):
    """How one measure of a reference ticket changed between two versions (REQ-T11-07, criteria 2 and 3).

    Attributes:
        ticket (str): The reference ticket's name.
        measure (str): The name of the measure.
        better (str): The direction that is better, ``higher`` or ``lower``.
        current (MeasureSpread): The spread of the current version, or of the recorded baseline.
        changed (MeasureSpread): The spread of the changed version.
        worse (bool): Whether the changed version is worse than the current one beyond the current spread.
    """

    ticket: str
    measure: str
    better: str
    current: MeasureSpread
    changed: MeasureSpread
    worse: bool
