from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.adoption.rule.rule import ExtractedRule


class SettingMerge:
    """Make one rule of the rules that say the same in the same language (BR-F2-05).

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - Two rules are the same when their language and statement are equal.
        - The merged rule keeps the id and the place of the first, and every source and enforcer once.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the merger.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, rules: List[ExtractedRule]) -> List[ExtractedRule]:
        """Merge the rules that are the same.

        Args:
            rules (List[ExtractedRule]): The rules, in the order they were read.

        Returns:
            List[ExtractedRule]: One rule per language and statement, in the order of first appearance.
        """
        merged: Dict[Tuple[Optional[str], str], ExtractedRule] = {}
        for rule in rules:
            key = (rule.language, rule.statement)
            first = merged.get(key)
            if first is None:
                merged[key] = rule
                continue
            sources = list(first.sources) + [source for source in rule.sources if source not in first.sources]
            enforcers = list(first.enforcers) + [item for item in rule.enforcers if item not in first.enforcers]
            merged[key] = first.model_copy(
                update={"sources": sources, "enforcers": enforcers, "enforced": bool(enforcers)}
            )
            self.logger.debug("Merged the rule %s into %s.", rule.id, first.id)
        self.logger.info("Merged %d rules into %d.", len(rules), len(merged))
        return list(merged.values())
