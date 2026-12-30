from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.e2e.benchmark.spread.spread import MeasureSpread


class BaselineRecord(NamedTuple):
    """What the baseline file keeps of one paid run of the replay suite (REQ-T11-07, criterion 7).

    Attributes:
        release (str): The release the paid run was made for, ``unreleased`` before any.
        mode (str): ``pending``, ``stand-in`` or ``full``.
        cost_usd (float): The cost of the run that recorded it, in US dollars.
        spreads (List[MeasureSpread]): The spread of each model measure on each reference ticket.

    Notes:
        The format is the plan's proposal (TKT-8). ``ReplayBaseline`` writes it as JSON.
    """

    release: str
    mode: str
    cost_usd: float
    spreads: List[MeasureSpread]
