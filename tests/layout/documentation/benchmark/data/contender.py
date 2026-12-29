from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Contender(NamedTuple):
    """One tool the benchmark presents (REQ-T11-10).

    Attributes:
        id (str): The id of the contender.
        name (str): Its name.
        maker (str): Who makes it.
        version (str): The version described.
        summary (str): What it is, in a sentence.
        scored (bool): Whether it is scored in the matrix.
        sources (List[Source]): The pages its description rests on.
    """

    id: str
    name: str
    maker: str
    version: str
    summary: str
    scored: bool
    sources: List[Source]
