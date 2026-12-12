from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, FrozenSet, List


class TopicCondition:
    """The condition language of a topic or a question: terms joined by ``and`` and ``or``, with no parentheses.

    Attributes:
        ALWAYS (ClassVar[str]): The term that is always true.
        GUI (ClassVar[str]): The term true for a project that has a graphical interface.
        EXISTING (ClassVar[str]): The term true for an existing project.
        MODULE_PREFIX (ClassVar[str]): The prefix of a module term.
        LANGUAGE_PREFIX (ClassVar[str]): The prefix of a language term.
        ANSWER_PREFIX (ClassVar[str]): The prefix of an answer term.
        AND (ClassVar[str]): The conjunction, which binds tighter than ``or``.
        OR (ClassVar[str]): The disjunction.
        AND_SPLIT (ClassVar[str]): The pattern that splits on the word ``and``, with whitespace around it.
        OR_SPLIT (ClassVar[str]): The pattern that splits on the word ``or``, with whitespace around it.
        MODULES (ClassVar[FrozenSet[str]]): The names a module term accepts.
        TOPIC_ID (ClassVar[re.Pattern[str]]): The shape of a topic ID.
        QUESTION_ID (ClassVar[re.Pattern[str]]): The shape of a question ID.
        PACK_ID (ClassVar[re.Pattern[str]]): The shape of a pack ID.
    """

    ALWAYS: ClassVar[str] = "always"
    GUI: ClassVar[str] = "gui"
    EXISTING: ClassVar[str] = "existing"
    MODULE_PREFIX: ClassVar[str] = "module:"
    LANGUAGE_PREFIX: ClassVar[str] = "language:"
    ANSWER_PREFIX: ClassVar[str] = "answer:"
    AND: ClassVar[str] = " and "
    OR: ClassVar[str] = " or "
    AND_SPLIT: ClassVar[str] = r"\s+and\s+"
    OR_SPLIT: ClassVar[str] = r"\s+or\s+"
    MODULES: ClassVar[FrozenSet[str]] = frozenset({"board", "qa", "rules", "specs", "tickets"})
    TOPIC_ID: ClassVar[re.Pattern[str]] = re.compile(r"^(FT|TT)-[0-9]{2,}$")
    QUESTION_ID: ClassVar[re.Pattern[str]] = re.compile(r"^(FT|TT)-[0-9]{2,}[.][0-9]+$")
    PACK_ID: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9-]*$")

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _is_term(term: str) -> bool:
        """Tell whether one term is valid.

        Args:
            term (str): A stripped term.

        Returns:
            bool: True when the term is one the language knows.
        """
        if term in (TopicCondition.ALWAYS, TopicCondition.GUI, TopicCondition.EXISTING):
            return True
        if term.startswith(TopicCondition.MODULE_PREFIX):
            return term.removeprefix(TopicCondition.MODULE_PREFIX) in TopicCondition.MODULES
        if term.startswith(TopicCondition.LANGUAGE_PREFIX):
            return TopicCondition.PACK_ID.match(term.removeprefix(TopicCondition.LANGUAGE_PREFIX)) is not None
        if term.startswith(TopicCondition.ANSWER_PREFIX):
            return TopicCondition.TOPIC_ID.match(term.removeprefix(TopicCondition.ANSWER_PREFIX)) is not None
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def alternatives(expression: str) -> List[List[str]]:
        """Split an expression into its alternatives, each a list of terms that must all hold.

        Args:
            expression (str): The condition.

        Returns:
            List[List[str]]: One list of stripped terms for each ``or`` part.
        """
        return [
            [term.strip() for term in re.split(TopicCondition.AND_SPLIT, part)]
            for part in re.split(TopicCondition.OR_SPLIT, expression)
        ]

    @staticmethod
    def is_valid(expression: str) -> bool:
        """Tell whether an expression is valid.

        Args:
            expression (str): The condition.

        Returns:
            bool: True when it is not empty and every term is valid.
        """
        if not expression.strip():
            return False
        return all(TopicCondition._is_term(term) for part in TopicCondition.alternatives(expression) for term in part)

    @staticmethod
    def answers(expression: str) -> List[str]:
        """List the topic IDs an expression depends on.

        Args:
            expression (str): The condition.

        Returns:
            List[str]: The topic ID of each ``answer:`` term, in order.
        """
        return [
            term.removeprefix(TopicCondition.ANSWER_PREFIX)
            for part in TopicCondition.alternatives(expression)
            for term in part
            if term.startswith(TopicCondition.ANSWER_PREFIX)
        ]
