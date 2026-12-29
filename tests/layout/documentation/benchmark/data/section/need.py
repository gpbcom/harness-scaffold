from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Need(NamedTuple):
    """A need another tool than the engine fits better (REQ-T11-10).

    Attributes:
        id (str): The id of the need.
        need (str): The need.
        tools (List[str]): The ids of the contenders that fit it better.
        why (str): Why they do, with no final full stop.
        criteria (List[str]): The ids of the criteria the need touches.
        weak_point (bool): Whether it is a weak point of the engine.
        sources (List[Source]): The pages the statement rests on.
    """

    id: str
    need: str
    tools: List[str]
    why: str
    criteria: List[str]
    weak_point: bool
    sources: List[Source]
