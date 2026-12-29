from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Profile(NamedTuple):
    """What one contender but the engine is good and bad at (REQ-T11-10).

    Attributes:
        contender (str): The id of the contender.
        what (str): What it is.
        strengths (List[str]): What it does well.
        gaps (List[str]): What it lacks.
        choose_when (str): When to choose it.
        sources (List[Source]): The pages the profile rests on.
    """

    contender: str
    what: str
    strengths: List[str]
    gaps: List[str]
    choose_when: str
    sources: List[Source]
