from __future__ import annotations

# Standard library imports
from typing import Dict, NamedTuple, Optional


class ApiCall(NamedTuple):
    """One API call of a transcript, counted once.

    Attributes:
        moment (Optional[float]): When its row was written, ``None`` when unreadable.
        usage (Dict[str, int]): Its tokens by kind of ``TranscriptReader.TOKEN_KINDS``.
        model (str): The model that answered.
    """

    moment: Optional[float]
    usage: Dict[str, int]
    model: str
