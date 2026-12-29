from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class Criterion(NamedTuple):
    """One criterion the contenders are scored on (REQ-T11-10).

    Attributes:
        id (str): The id of the criterion.
        title (str): Its title.
        group (str): The id of its group.
        head_to_head (Optional[str]): The id of the criterion of the head-to-head result, ``None`` without one.
    """

    id: str
    title: str
    group: str
    head_to_head: Optional[str]
