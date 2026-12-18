from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import List

# First-party imports
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage


class SyntaxTreeEngine(ABC):
    """The one interface through which a structure rule reaches a syntax-tree engine.

    Notes:
        - The choice of the engine is an assumption while Q15 is open.
        - Another engine is another subclass of this class, and nothing else changes.
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]:
        """Give the lines on which a match of the query starts.

        Args:
            language (TreeLanguage): The language of the source.
            query (str): The query to match against the syntax tree.
            source (str): The source text to judge.

        Returns:
            List[int]: The 1-based lines, ascending and without duplicates, empty when nothing matches.

        Raises:
            SERuleEnforcerRunError: When the query does not compile for the language, is empty or has no capture.
        """
