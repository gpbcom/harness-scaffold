from __future__ import annotations

# Standard library imports
import datetime as dt
from typing import NamedTuple, Set


class MergedTickets(NamedTuple):
    """The tickets merged on ``develop``.

    Attributes:
        done (Set[str]): The IDs of the merged tickets.
        last (dt.date): The day of the last one, or today when none is merged.
    """

    done: Set[str]
    last: dt.date
