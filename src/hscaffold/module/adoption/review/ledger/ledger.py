from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule


class ReviewLedger:
    """Hold the decisions of the review and apply them to the extracted rules (UC-F2-06, BR-F2-03).

    Attributes:
        DECIDED (ClassVar[Set[ExtractedRuleStatus]]): The statuses a decision gives a rule.
        decisions (Dict[str, ReviewDecision]): The decisions, by rule id.
        logger (Logger): Logger instance.

    Notes:
        - It does no IO.
        - **A statement's text is never logged.**
    """

    DECIDED: ClassVar[Set[ExtractedRuleStatus]] = {
        ExtractedRuleStatus.CONFIRMED,
        ExtractedRuleStatus.EDITED,
        ExtractedRuleStatus.REJECTED,
    }

    def __init__(self, decisions: Optional[Sequence[ReviewDecision]] = None, logger: Optional[Logger] = None) -> None:
        """Create the ledger.

        Args:
            decisions (Optional[Sequence[ReviewDecision]]): The decisions already saved.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.decisions: Dict[str, ReviewDecision] = {decision.id: decision for decision in decisions or []}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rebuilt(self, rule: ExtractedRule, status: ExtractedRuleStatus, **changes: Optional[str]) -> ExtractedRule:
        """Build a new rule by validating the dump of the old one with the changes.

        Args:
            rule (ExtractedRule): The old rule.
            status (ExtractedRuleStatus): The new status.
            **changes (Optional[str]): The fields to replace, by name.

        Returns:
            ExtractedRule: The new rule.
        """
        self.logger.debug("Rebuilding %s as %s.", rule.id, status.value)
        values = rule.model_dump(by_alias=False)
        values.update(changes)
        values["status"] = status
        return ExtractedRule.model_validate(values)

    def _pairs(self, rules: Sequence[ExtractedRule]) -> List[Tuple[str, str]]:
        """List the sorted pairs of present rules where either lists the other as a conflict.

        Args:
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            List[Tuple[str, str]]: The pairs, lower id first.
        """
        present = {rule.id for rule in rules}
        pairs: Set[Tuple[str, str]] = set()
        for rule in rules:
            for other in rule.conflicts_with:
                if other in present and other != rule.id:
                    pairs.add((min(rule.id, other), max(rule.id, other)))
        self.logger.debug("Found %d conflicting pairs.", len(pairs))
        return sorted(pairs)

    ############################
    # Publicly Exposed Methods #
    ############################

    def extracted_statement(self, rule: ExtractedRule) -> str:
        """Give the statement of a rule as it was extracted.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: Its original statement when set, else its statement.
        """
        return rule.original_statement if rule.original_statement is not None else rule.statement

    def decision_for(self, rule: ExtractedRule) -> Optional[ReviewDecision]:
        """Find the decision that applies to a rule, never a stale one.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            Optional[ReviewDecision]: The decision of its id whose statement matches, else ``None``.
        """
        decision = self.decisions.get(rule.id)
        if decision is None:
            return None
        if decision.statement != self.extracted_statement(rule):
            self.logger.debug("The decision of %s is stale.", rule.id)
            return None
        return decision

    def is_decided(self, rule: ExtractedRule) -> bool:
        """Tell whether a decision applies to a rule.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            bool: Whether there is one.
        """
        return self.decision_for(rule) is not None

    def apply(self, rule: ExtractedRule) -> ExtractedRule:
        """Apply the decision of a rule to it.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            ExtractedRule: The rule with the decision applied, or the rule itself without a decision.
        """
        decision = self.decision_for(rule)
        if decision is None:
            return rule
        self.logger.debug("Applying the %s decision to %s.", decision.status.value, rule.id)
        if decision.status == DecisionStatus.EDITED:
            return self._rebuilt(
                rule,
                ExtractedRuleStatus.EDITED,
                statement=decision.edited_statement,
                original_statement=self.extracted_statement(rule),
            )
        if decision.status == DecisionStatus.CONFIRMED:
            return self._rebuilt(rule, ExtractedRuleStatus.CONFIRMED)
        return self._rebuilt(rule, ExtractedRuleStatus.REJECTED)

    def decide(
        self, rule: ExtractedRule, status: DecisionStatus, edited_statement: Optional[str] = None
    ) -> ExtractedRule:
        """Record a decision about a rule, replacing the earlier one, and apply it.

        Args:
            rule (ExtractedRule): The rule.
            status (DecisionStatus): What the person decided.
            edited_statement (Optional[str]): The new statement, for an edit.

        Returns:
            ExtractedRule: The rule with the decision applied.
        """
        decision = ReviewDecision(
            id=rule.id,
            statement=self.extracted_statement(rule),
            status=status,
            edited_statement=edited_statement,
        )
        self.decisions[rule.id] = decision
        self.logger.debug("Recorded the %s decision of %s.", status.value, rule.id)
        return self.apply(rule)

    def saved(self) -> List[ReviewDecision]:
        """List every decision, stale ones included.

        Returns:
            List[ReviewDecision]: The decisions, sorted by id.
        """
        return [self.decisions[key] for key in sorted(self.decisions)]

    def unresolved_conflicts(self, rules: Sequence[ExtractedRule]) -> List[Tuple[str, str]]:
        """List the conflicts the person has not settled.

        Args:
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            List[Tuple[str, str]]: The sorted pairs (lower id, higher id) not resolved.
        """
        status = {rule.id: self.apply(rule).status for rule in rules}
        unresolved: List[Tuple[str, str]] = []
        for first, second in self._pairs(rules):
            rejected = ExtractedRuleStatus.REJECTED
            both = status[first] == rejected and status[second] == rejected
            one = (status[first] == rejected and status[second] in self.DECIDED) or (
                status[second] == rejected and status[first] in self.DECIDED
            )
            if not (both or one):
                unresolved.append((first, second))
        self.logger.debug("%d conflicts are unresolved.", len(unresolved))
        return unresolved

    def accepted(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """List the applied rules the person kept and that no unresolved conflict holds back.

        Args:
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            List[ExtractedRule]: The confirmed or edited rules, in input order.
        """
        held = {rule_id for pair in self.unresolved_conflicts(rules) for rule_id in pair}
        kept = (ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED)
        applied = [self.apply(rule) for rule in rules]
        result = [rule for rule in applied if rule.status in kept and rule.id not in held]
        self.logger.debug("%d of %d rules are accepted.", len(result), len(rules))
        return result

    def waiting(self, rules: Sequence[ExtractedRule]) -> int:
        """Count the rules that are neither accepted nor rejected.

        Args:
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            int: The number of rules still waiting.
        """
        accepted = {rule.id for rule in self.accepted(rules)}
        rejected = [rule for rule in rules if self.apply(rule).status == ExtractedRuleStatus.REJECTED]
        count = len(rules) - len(accepted) - len(rejected)
        self.logger.debug("%d rules are waiting.", count)
        return count
