from __future__ import annotations

# Standard library imports
from typing import Dict, NamedTuple, Set, Tuple


class SourceIndex(NamedTuple):
    """The public names of the Python sources of a tree, and the files that import each.

    Attributes:
        files (Dict[str, str]): The path of each module, by its dotted name.
        defined (Dict[str, Set[str]]): The public classes and functions each module defines.
        aliases (Dict[Tuple[str, str], Tuple[str, str]]): Each name a package re-exports, with where it comes from.
        importers (Dict[Tuple[str, str], Set[str]]): The files that import each defined name, its own file left out.
    """

    files: Dict[str, str]
    defined: Dict[str, Set[str]]
    aliases: Dict[Tuple[str, str], Tuple[str, str]]
    importers: Dict[Tuple[str, str], Set[str]]
