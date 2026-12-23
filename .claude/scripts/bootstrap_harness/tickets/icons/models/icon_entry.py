from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Tuple


class IconEntry(NamedTuple):
    """One entry of the list of icons the documents take theirs from (REQ-T07-09).

    Attributes:
        name (str): The entry's name in the list, kebab-case.
        group (str): The group of the entry, as the list writes it.
        icon (str): The icon of the entry.
        words (Tuple[str, ...]): The words of the entry, as written.
    """

    name: str
    group: str
    icon: str
    words: Tuple[str, ...]
