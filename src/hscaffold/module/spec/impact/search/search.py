from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.module.spec.tree.tree import SpecTree


class IdSearch:
    """The search of asked IDs in a text, with the line of each.

    Attributes:
        spec_ids (List[str]): The asked IDs, in the order given.
        pattern (str): The regular expression of any of them, bounded as ``spec check`` bounds an ID.
        logger (Logger): The logger of the search.
    """

    def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None:
        """Create the search of some IDs.

        Args:
            spec_ids (Sequence[str]): The IDs to find.
            logger (Optional[Logger]): The logger to use. Defaults to the logger of the module.
        """
        self.spec_ids: List[str] = list(spec_ids)
        alternation = "|".join(re.escape(spec_id) for spec_id in self.spec_ids)
        self.pattern: str = f"{SpecTree.BEFORE}(?:{alternation}){SpecTree.AFTER}"
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]:
        """Group pairs of a line and an ID into one entry per line.

        Args:
            found (Sequence[Tuple[int, str]]): The pairs of a line and an ID.

        Returns:
            List[Tuple[int, List[str]]]: One entry per line, sorted by line, each ID once in the order asked.
        """
        by_line: Dict[int, Set[str]] = {}
        for line, spec_id in found:
            by_line.setdefault(line, set()).add(spec_id)
        self.logger.debug("Grouped %d pairs into %d lines.", len(found), len(by_line))
        return [(line, [spec_id for spec_id in self.spec_ids if spec_id in by_line[line]]) for line in sorted(by_line)]

    def in_text(self, text: str) -> List[Tuple[int, List[str]]]:
        """Find the lines of a text that hold an asked ID.

        Args:
            text (str): The text to search.

        Returns:
            List[Tuple[int, List[str]]]: The lines from 1 with their IDs, as ``grouped`` gives them.

        Notes:
            - Runs for every event: the readers of the pages, the plans and the files log what they find.
            - A text that holds none of the IDs is refused by a plain ``in`` test, before any regular expression.
        """
        if not any(spec_id in text for spec_id in self.spec_ids):
            return []
        found = [(text.count("\n", 0, match.start()) + 1, match.group(0)) for match in re.finditer(self.pattern, text)]
        return self.grouped(found)
