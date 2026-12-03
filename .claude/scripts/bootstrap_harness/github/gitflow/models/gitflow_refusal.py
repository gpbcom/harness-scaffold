from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class GitflowRefusal(NamedTuple):
    """What a GitFlow rule refuses, and the way out.

    Attributes:
        reason (str): Why the git operation is refused.
        way_out (str): What to do instead.
    """

    reason: str
    way_out: str
