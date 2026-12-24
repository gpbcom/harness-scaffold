from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class CriterionGap(NamedTuple):
    """One criterion the subject of the head-to-head does not strictly win.

    Attributes:
        criterion_id (str): The criterion.
        reason (str): ``not-measured``, ``tie`` or ``loss``.
        next_step (str): The next step of the criterion.
    """

    criterion_id: str
    reason: str
    next_step: str
