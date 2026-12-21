from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule


class RuleJoin:
    """The join of a CI rule into the linter rule of the same check.

    Attributes:
        logger (Logger): The logger of the join.

    Notes:
        - A CI rule joins a linter rule only when their tools are equal (BR-F2-05).
        - Nothing else is merged.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the join.

        Args:
            logger (Optional[Logger]): The logger of the join.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target(self, joined: Sequence[ExtractedRule], found: ExtractedRule) -> Optional[int]:
        """Find the linter rule a CI rule joins.

        Args:
            joined (Sequence[ExtractedRule]): The rules joined so far.
            found (ExtractedRule): The rule to place.

        Returns:
            Optional[int]: The index of the linter rule, ``None`` when there is none.
        """
        if found.origin != ExtractedRuleOrigin.CI or not found.sources or found.sources[0].tool is None:
            return None
        tool = found.sources[0].tool
        self.logger.debug("Looking for the linter rule of the tool %s.", tool)
        for index, rule in enumerate(joined):
            if rule.origin == ExtractedRuleOrigin.LINTER and any(source.tool == tool for source in rule.sources):
                return index
        return None

    def _merge(self, linter: ExtractedRule, ci: ExtractedRule) -> ExtractedRule:
        """Merge a CI rule into a linter rule.

        Args:
            linter (ExtractedRule): The linter rule.
            ci (ExtractedRule): The CI rule.

        Returns:
            ExtractedRule: The linter rule with the sources and enforcers of both.
        """
        self.logger.debug("Joining %s into %s.", ci.id, linter.id)
        extra = [enforcer for enforcer in ci.enforcers if enforcer not in linter.enforcers]
        return ExtractedRule(
            id=linter.id,
            statement=linter.statement,
            origin=linter.origin,
            status=linter.status,
            sources=linter.sources + ci.sources,
            enforcers=linter.enforcers + extra,
            enforced=True,
            language=linter.language,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def join(self, rules: Sequence[ExtractedRule], found: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """Join the CI rules into the linter rules of the same tool.

        Args:
            rules (Sequence[ExtractedRule]): The rules read first.
            found (Sequence[ExtractedRule]): The rules to place after them.

        Returns:
            List[ExtractedRule]: The rules, then the found rules that joined none.
        """
        joined: List[ExtractedRule] = list(rules)
        for rule in found:
            index = self._target(joined, rule)
            if index is None:
                joined.append(rule)
            else:
                joined[index] = self._merge(joined[index], rule)
        self.logger.info("Joined %d rule(s) into %d.", len(rules) + len(found), len(joined))
        return joined
