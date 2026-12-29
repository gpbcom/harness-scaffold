from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Context(NamedTuple):
    """One situation and the tools that suit it (REQ-T11-10).

    Attributes:
        context (str): The situation.
        use (List[str]): The ids of the contenders to use.
        why (str): Why they suit it.
        engine (str): Where Harness-Scaffold stands in it.
        sources (List[Source]): The pages the statement rests on.
    """

    context: str
    use: List[str]
    why: str
    engine: str
    sources: List[Source]
