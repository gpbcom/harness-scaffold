from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.project.fact.facts import ProjectFacts
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption
from hscaffold.model.module.setup.interview.topic.question.question import TopicQuestion
from hscaffold.model.module.setup.interview.topic.topic import Topic


class TopicSelection:
    """Decides which topics, questions and options of a catalogue a project is asked.

    Attributes:
        logger (Logger): The logger of the selection.

    Notes:
        - The catalogue passed in is never changed: each selected topic is a copy.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the selection.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _term_holds(self, term: str, facts: ProjectFacts) -> bool:
        """Tell whether one term holds.

        Args:
            term (str): A stripped term.
            facts (ProjectFacts): The facts of the project.

        Returns:
            bool: True when the term holds.
        """
        result = False
        if term == TopicCondition.ALWAYS:
            result = True
        elif term == TopicCondition.GUI:
            result = facts.gui
        elif term == TopicCondition.EXISTING:
            result = facts.existing
        elif term.startswith(TopicCondition.MODULE_PREFIX):
            result = term.removeprefix(TopicCondition.MODULE_PREFIX) in facts.modules
        elif term.startswith(TopicCondition.LANGUAGE_PREFIX):
            result = term.removeprefix(TopicCondition.LANGUAGE_PREFIX) in facts.languages
        elif term.startswith(TopicCondition.ANSWER_PREFIX):
            result = term.removeprefix(TopicCondition.ANSWER_PREFIX) in facts.opening_answers
        self.logger.debug("Term %r is %s.", term, result)
        return result

    def _added_applies(self, added_by: Optional[str], facts: ProjectFacts) -> bool:
        """Tell whether an item added by a pack applies.

        Args:
            added_by (Optional[str]): The pack that adds the item, or ``None``.
            facts (ProjectFacts): The facts of the project.

        Returns:
            bool: True when the item is not added by a pack or the pack is chosen.
        """
        return added_by is None or added_by in facts.languages

    def _select_question(self, question: TopicQuestion, facts: ProjectFacts) -> Optional[TopicQuestion]:
        """Keep a question and its applying options, or drop it.

        Args:
            question (TopicQuestion): The question.
            facts (ProjectFacts): The facts of the project.

        Returns:
            Optional[TopicQuestion]: A copy with the applying options, or ``None`` when it is not asked.
        """
        if question.condition is not None and not self.holds(question.condition, facts):
            self.logger.debug("Question %s is not asked: its condition does not hold.", question.id)
            return None
        if not self._added_applies(question.added_by, facts):
            self.logger.debug("Question %s is not asked: its pack is not chosen.", question.id)
            return None
        options: List[TopicOption] = [
            option for option in question.options if self._added_applies(option.added_by, facts)
        ]
        return question.model_copy(update={"options": options})

    ############################
    # Publicly Exposed Methods #
    ############################

    def holds(self, condition: str, facts: ProjectFacts) -> bool:
        """Tell whether a condition holds for a project.

        Args:
            condition (str): The condition, terms joined by ``and`` and ``or``.
            facts (ProjectFacts): The facts of the project.

        Returns:
            bool: True when every term of one alternative holds.
        """
        result = any(
            all(self._term_holds(term, facts) for term in part) for part in TopicCondition.alternatives(condition)
        )
        self.logger.debug("Condition %r %s.", condition, "holds" if result else "does not hold")
        return result

    def select(self, catalogue: Catalog, facts: ProjectFacts) -> List[Topic]:
        """Select the topics a project is asked, with their applying questions and options.

        Args:
            catalogue (``Catalog``): The catalogue, never changed.
            facts (ProjectFacts): The facts of the project.

        Returns:
            List[Topic]: Copies of the selected topics, in catalogue order.
        """
        selected: List[Topic] = []
        for topic in catalogue.topics:
            if not self.holds(topic.condition, facts):
                self.logger.debug("Topic %s is not asked.", topic.id)
                continue
            questions: List[TopicQuestion] = []
            for question in topic.questions:
                kept = self._select_question(question, facts)
                if kept is not None:
                    questions.append(kept)
            selected.append(topic.model_copy(update={"questions": questions}))
        self.logger.info("Selected %d of %d topics.", len(selected), len(catalogue.topics))
        return selected
