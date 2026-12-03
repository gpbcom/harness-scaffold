from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple, Optional

# First-party imports
from bootstrap_harness.specs.models.spec_id_citation import SpecIdCitation


class SpecIdFile(NamedTuple):
    """The specification IDs written in one file.

    Attributes:
        path (str): The file, relative to the root in POSIX form when it is under it, otherwise as given.
        spec_id (Optional[str]): The ID the file name carries, or ``None``.
        citations (List[SpecIdCitation]): Every ID written in the file, in line then column order.
    """

    path: str
    spec_id: Optional[str]
    citations: List[SpecIdCitation]
