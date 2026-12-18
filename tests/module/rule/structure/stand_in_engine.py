from __future__ import annotations

# Standard library imports
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.engine.engine import SyntaxTreeEngine


class StandInEngine(SyntaxTreeEngine):
    """A syntax tree engine that answers the lines it was given, and records each call.

    Attributes:
        answer (List[int]): The lines it answers.
        refusal (Optional[SERuleEnforcerRunError]): The error it raises instead, when there is one.
        calls (List[Tuple[TreeLanguage, str, str]]): The (language, query, source) of each call.
    """

    def __init__(self, answer: List[int], refusal: Optional[SERuleEnforcerRunError] = None) -> None:
        """Create the stand-in.

        Args:
            answer (List[int]): The lines it answers.
            refusal (Optional[SERuleEnforcerRunError]): The error it raises instead of answering.
        """
        self.answer = answer
        self.refusal = refusal
        self.calls: List[Tuple[TreeLanguage, str, str]] = []

    def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]:
        """Record the call and answer the given lines.

        Args:
            language (TreeLanguage): The language of the source.
            query (str): The text of the query.
            source (str): The text of the source.

        Returns:
            List[int]: The given lines.

        Raises:
            SERuleEnforcerRunError: The given refusal, when there is one.
        """
        self.calls.append((language, query, source))
        if self.refusal is not None:
            raise self.refusal
        return list(self.answer)
