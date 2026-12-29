from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class Figure(NamedTuple):
    """One measured figure of the evidence (REQ-T11-10).

    Attributes:
        id (str): The id of the figure.
        label (str): What it counts.
        value (str): The figure, such as ``1.24 billion``.
        basis (str): What measured it and when.
        sources (List[Source]): The pages the figure rests on.
    """

    id: str
    label: str
    value: str
    basis: str
    sources: List[Source]
