from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class MarkdownSections:
    """The ``## `` sections of one Markdown page, its comments removed.

    Attributes:
        headings (List[str]): The heading of each section, in the order of the page.
        bodies (Dict[str, str]): The body of each section by its heading, each line ending with a new line.
    """

    headings: List[str]
    bodies: Dict[str, str]
