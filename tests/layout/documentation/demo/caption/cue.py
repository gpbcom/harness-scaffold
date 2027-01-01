from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class Cue(NamedTuple):
    """One cue of a WebVTT caption track.

    Attributes:
        start_s (float): When the cue appears.
        end_s (float): When the cue disappears.
        lines (List[str]): The caption lines.
    """

    start_s: float
    end_s: float
    lines: List[str]
