from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.source import RuleSource


class RuleMerge:
    """Merge the rules found by several sources into one rule each, and flag the conflicts (BR-F2-05).

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - ``merge`` does no IO, never raises for valid rules and is idempotent.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the merge.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self, rule: ExtractedRule) -> Set[Tuple[str, str]]:
        """List the non-empty (tool, setting) pairs of the sources of a rule.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            Set[Tuple[str, str]]: The pairs.
        """
        return {(source.tool, source.setting) for source in rule.sources if source.tool and source.setting}

    def _conflicts(self, rules: Sequence[ExtractedRule], texts: List[str]) -> List[Set[str]]:
        """Find the conflicts of each rule: its own, and those of a shared setting with another statement.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            texts (List[str]): The normalised statements, in the order of the rules.

        Returns:
            List[Set[str]]: The ids each rule conflicts with, in the order of the rules.
        """
        found = [set(rule.conflicts_with) for rule in rules]
        settings = [self._settings(rule) for rule in rules]
        for first in range(len(rules)):
            for second in range(first + 1, len(rules)):
                if texts[first] != texts[second] and settings[first] & settings[second]:
                    found[first].add(rules[second].id)
                    found[second].add(rules[first].id)
                    self.logger.debug("Rules %s and %s conflict.", rules[first].id, rules[second].id)
        return found

    def _groups(self, rules: Sequence[ExtractedRule], texts: List[str], conflicts: List[Set[str]]) -> List[List[int]]:
        """Group the rules that state the same thing and do not conflict.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            texts (List[str]): The normalised statements.
            conflicts (List[Set[str]]): The ids each rule conflicts with.

        Returns:
            List[List[int]]: The indexes of each group, in input order.
        """
        groups: List[List[int]] = []
        for index in range(len(rules)):
            for group in groups:
                if all(self._same(rules, texts, conflicts, member, index) for member in group):
                    group.append(index)
                    break
            else:
                groups.append([index])
        self.logger.debug("Grouped %d rules into %d.", len(rules), len(groups))
        return groups

    def _same(
        self, rules: Sequence[ExtractedRule], texts: List[str], conflicts: List[Set[str]], first: int, second: int
    ) -> bool:
        """Tell whether two rules are the same rule.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            texts (List[str]): The normalised statements.
            conflicts (List[Set[str]]): The ids each rule conflicts with.
            first (int): The index of the first rule.
            second (int): The index of the second rule.

        Returns:
            bool: ``True`` when the statements are equal and neither rule lists the other as a conflict.
        """
        return (
            texts[first] == texts[second]
            and rules[second].id not in conflicts[first]
            and rules[first].id not in conflicts[second]
        )

    def _build(
        self, rules: Sequence[ExtractedRule], group: List[int], conflicts: List[Set[str]], kept_ids: Dict[str, str]
    ) -> ExtractedRule:
        """Build the rule a group becomes.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            group (List[int]): The indexes of the group.
            conflicts (List[Set[str]]): The ids each rule conflicts with.
            kept_ids (Dict[str, str]): The id each rule id is merged into.

        Returns:
            ExtractedRule: The merged rule.
        """
        members = [rules[index] for index in group]
        kept = next((rule for rule in members if rule.origin != ExtractedRuleOrigin.INFERRED), members[0])
        sources: List[RuleSource] = []
        enforcers: List[str] = []
        for member in members:
            sources.extend(source for source in member.sources if source not in sources)
            enforcers.extend(name for name in member.enforcers if name not in enforcers)
        wanted: Set[str] = set()
        for index in group:
            wanted.update(kept_ids.get(other, other) for other in conflicts[index])
        wanted.discard(kept.id)
        self.logger.debug("Merged %d rules into %s.", len(members), kept.id)
        return ExtractedRule(
            id=kept.id,
            statement=kept.statement,
            original_statement=kept.original_statement,
            origin=kept.origin,
            status=kept.status,
            sources=sources,
            enforcers=enforcers,
            enforced=any(member.enforced for member in members),
            language=kept.language,
            conflicts_with=sorted(wanted),
            decided_by=kept.decided_by,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, statement: str) -> str:
        """Normalise a statement to compare it with another.

        Args:
            statement (str): The statement.

        Returns:
            str: The statement casefolded, with one space for each run of whitespace, stripped, without one
                trailing full stop.
        """
        text = " ".join(statement.casefold().split())
        self.logger.debug("Normalised a statement of %d characters.", len(text))
        return text[:-1] if text.endswith(".") else text

    def merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """Merge the rules that state the same thing and flag those that conflict.

        Args:
            rules (Sequence[ExtractedRule]): The rules, in input order.

        Returns:
            List[ExtractedRule]: The merged rules, in the input order of the rules kept.
        """
        texts = [self.normalise(rule.statement) for rule in rules]
        conflicts = self._conflicts(rules, texts)
        groups = self._groups(rules, texts, conflicts)
        kept_ids: Dict[str, str] = {}
        for group in groups:
            members = [rules[index] for index in group]
            kept = next((rule for rule in members if rule.origin != ExtractedRuleOrigin.INFERRED), members[0])
            for member in members:
                kept_ids[member.id] = kept.id
        merged = [self._build(rules, group, conflicts, kept_ids) for group in groups]
        result = merged
        self.logger.info("Merged %d rules into %d.", len(rules), len(result))
        return result
