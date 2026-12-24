"""The rules made from the conventions an agent inferred (BR-F2-03, BR-F2-05)."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource


class InferredRuleMaker:
    """Turns inferred conventions into proposed rules: the engine, not the agent, decides their status.

    Attributes:
        ID_PREFIX (ClassVar[str]): What every rule id starts with.
        PROPOSED_LABEL (ClassVar[str]): The label of a rule the person has not confirmed.
        read_by (str): The id of the AI tool adapter that ran the agent.
        logger (Logger): The logger of the maker.
    """

    ID_PREFIX: ClassVar[str] = "AR-"
    PROPOSED_LABEL: ClassVar[str] = "(Proposed)"

    def __init__(self, read_by: str, logger: Optional[Logger] = None) -> None:
        """Create the maker of one agent run.

        Args:
            read_by (str): The id of the AI tool adapter that ran the agent.
            logger (Optional[Logger]): The logger of the maker.
        """
        self.read_by = read_by
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _key(self, statement: str) -> str:
        """Reduce a statement to what makes two statements the same.

        Args:
            statement (str): A statement.

        Returns:
            str: The statement casefolded, its runs of whitespace collapsed and its trailing ``.`` removed.

        Notes:
            - Runs for every event: ``make`` logs the counts of new and merged rules.
        """
        text = " ".join(statement.casefold().split())
        return text.removesuffix(".").rstrip()

    def _next_number(self, rules: Sequence[ExtractedRule]) -> int:
        """Give the number of the next rule id.

        Args:
            rules (Sequence[ExtractedRule]): The rules so far.

        Returns:
            int: One more than the highest number among the ids, or 1.
        """
        number = max((int(rule.id.removeprefix(self.ID_PREFIX)) for rule in rules), default=0) + 1
        self.logger.debug("The next rule number is %d.", number)
        return number

    ############################
    # Publicly Exposed Methods #
    ############################

    def make(self, conventions: Sequence[InferredConvention], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """Add one proposed rule per convention, or its evidence to the rule it restates.

        Args:
            conventions (Sequence[InferredConvention]): The conventions, each with checked evidence.
            rules (Sequence[ExtractedRule]): The rules already extracted.

        Returns:
            List[ExtractedRule]: A new list: the given rules in order, then the new ones.
        """
        made = list(rules)
        positions = {self._key(rule.statement): index for index, rule in reversed(list(enumerate(made)))}
        number = self._next_number(made)
        merged = 0
        for convention in conventions:
            sources = [
                RuleSource(kind=RuleSourceKind.INFERRED, path=item.path, line_start=item.line, read_by=self.read_by)
                for item in convention.evidence
            ]
            key = self._key(convention.statement)
            if key in positions:
                rule = made[positions[key]]
                made[positions[key]] = rule.model_copy(update={"sources": [*rule.sources, *sources]})
                merged += 1
                continue
            positions[key] = len(made)
            made.append(
                ExtractedRule(
                    id=f"{self.ID_PREFIX}{number:02d}",
                    statement=convention.statement,
                    origin=ExtractedRuleOrigin.INFERRED,
                    status=ExtractedRuleStatus.PROPOSED,
                    sources=sources,
                )
            )
            number += 1
        self.logger.info("Made %d proposed rules and merged %d conventions.", len(made) - len(rules), merged)
        return made

    def label(self, rule: ExtractedRule) -> str:
        """Give the statement of a rule as shown to the person.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: The statement, followed by ``PROPOSED_LABEL`` when the rule is proposed.
        """
        return (
            f"{rule.statement} {self.PROPOSED_LABEL}" if rule.status == ExtractedRuleStatus.PROPOSED else rule.statement
        )
