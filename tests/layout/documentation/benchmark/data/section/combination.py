from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Combination(NamedTuple):
    """Tools that are used together (REQ-T11-10).

    Attributes:
        title (str): The title of the combination.
        tools (List[str]): The ids of the contenders combined.
        how (str): How they are combined.
        why (str): Why they are combined.
        sources (List[Source]): The pages the combination rests on.
    """

    title: str
    tools: List[str]
    how: str
    why: str
    sources: List[Source]
