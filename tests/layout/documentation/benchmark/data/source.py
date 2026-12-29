from __future__ import annotations

# Standard library imports
import datetime
from typing import NamedTuple, Optional


class Source(NamedTuple):
    """One page a statement of the benchmark rests on (REQ-T11-10).

    Attributes:
        url (str): The address of the page.
        read (Optional[datetime.date]): The day the page was read, ``None`` when not stated.
        vendor (bool): Whether the maker of the contender published the page.
    """

    url: str
    read: Optional[datetime.date]
    vendor: bool
