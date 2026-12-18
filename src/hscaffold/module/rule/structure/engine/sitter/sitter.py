from __future__ import annotations

# Standard library imports
from importlib import import_module
from logging import Logger, getLogger
from typing import List, Optional, Set

# Third-party imports
from tree_sitter import Language, Parser, Query, QueryCursor, QueryError

# First-party imports
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.engine.engine import SyntaxTreeEngine


class TreeSitterEngine(SyntaxTreeEngine):
    """The syntax-tree engine built on tree-sitter.

    Attributes:
        logger (Logger): The logger of the engine.

    Notes:
        - This is the only module of ``src/`` that imports ``tree_sitter``.
        - It loads a grammar by the names a pack declares.
        - **Neither the source nor the query is ever logged.**
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the engine, loading no grammar.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _grammar(self, language: TreeLanguage) -> Language:
        """Load the grammar of a language.

        Args:
            language (TreeLanguage): The language to load.

        Returns:
            Language: The tree-sitter language.

        Raises:
            SERuleEnforcerRunError: When the module cannot be imported or the function is missing or fails.
        """
        self.logger.debug("Loading the %s grammar.", language.id)
        try:
            return Language(getattr(import_module(language.module), language.function)())
        except Exception as error:
            self.logger.error("Cannot load the %s grammar: %s.", language.id, type(error).__name__)
            raise SERuleEnforcerRunError(
                "The grammar of the language cannot be loaded.",
                "Check that the pack's grammar package is installed and names a working function.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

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
        if not query.strip():
            self.logger.error("The %s query is empty.", language.id)
            raise SERuleEnforcerRunError(
                "The structure query is empty.",
                "Write a query with at least one capture.",
            )
        grammar = self._grammar(language)
        try:
            compiled = Query(grammar, query)
        except QueryError as error:
            self.logger.error("The %s query does not compile: %s.", language.id, type(error).__name__)
            raise SERuleEnforcerRunError(
                "The structure query does not compile for the language.",
                "Check the query against the grammar of the language.",
            ) from error
        if compiled.capture_count == 0:
            self.logger.error("The %s query has no capture.", language.id)
            raise SERuleEnforcerRunError(
                "The structure query has no capture.",
                "Capture at least one node with @name, or a rule would pass for nothing.",
            )
        tree = Parser(grammar).parse(source.encode("utf-8"))
        if tree.root_node.has_error:
            self.logger.warning("The %s source holds a syntax error, and is judged all the same.", language.id)
        found: Set[int] = set()
        matches = QueryCursor(compiled).matches(tree.root_node)
        for _, captures in matches:
            rows = [node.start_point.row for nodes in captures.values() for node in nodes]
            if rows:
                found.add(min(rows) + 1)
        self.logger.debug("The %s query matched %d times on %d lines.", language.id, len(matches), len(found))
        return sorted(found)
