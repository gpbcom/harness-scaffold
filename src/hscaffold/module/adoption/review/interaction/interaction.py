from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.enums import ReviewAction
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.interaction.statement import StatementPrompt
from hscaffold.module.adoption.review.ledger.ledger import ReviewLedger
from hscaffold.module.adoption.review.view.view import ReviewView


class ReviewInteraction:
    """Ask the person to confirm, edit or reject each rule, saving after each choice (UC-F2-06, S-F2-02).

    Attributes:
        KEYS (ClassVar[Dict[str, ReviewAction]]): The action of each key.
        DEFAULT_KEY (ClassVar[str]): The key of an empty answer.
        QUESTION (ClassVar[str]): The question, with the id of the rule.
        ANSWER_FROM (ClassVar[str]): The file that answers it without a terminal.
        console (TerminalConsole): The console to write and read through.
        view (ReviewView): The view that shows details and conflicts.
        ledger (ReviewLedger): The ledger that holds the decisions.
        file (ReviewFile): The file that keeps them.
        logger (Logger): Logger instance.

    Notes:
        - **The text typed is never logged.**
        - Errors of the prompts, such as input that ends, pass unchanged. The decisions made are already saved.
    """

    KEYS: ClassVar[Dict[str, ReviewAction]] = {
        "c": ReviewAction.CONFIRM,
        "e": ReviewAction.EDIT,
        "r": ReviewAction.REJECT,
        "a": ReviewAction.CONFIRM_GROUP,
        "d": ReviewAction.DETAILS,
        "n": ReviewAction.SKIP,
        "s": ReviewAction.SUMMARY,
        "q": ReviewAction.QUIT,
    }
    DEFAULT_KEY: ClassVar[str] = "d"
    QUESTION: ClassVar[str] = "Decide {rule_id}"
    ANSWER_FROM: ClassVar[str] = ".hscaffold/adoption/review.yaml"

    def __init__(
        self,
        console: TerminalConsole,
        view: ReviewView,
        ledger: ReviewLedger,
        file: ReviewFile,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the interaction.

        Args:
            console (TerminalConsole): The console to write and read through.
            view (ReviewView): The view.
            ledger (ReviewLedger): The ledger of the decisions.
            file (ReviewFile): The review file.
            logger (Optional[Logger]): Logger to use, a module logger by default.
        """
        self.console = console
        self.view = view
        self.ledger = ledger
        self.file = file
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ordered(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """Sort the rules by group, then by input order.

        Args:
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            List[ExtractedRule]: The rules in the order they are asked about.
        """
        ordered: List[ExtractedRule] = []
        for group in self.view.GROUP_ORDER:
            ordered.extend(rule for rule in rules if self.view.group_of(rule) == group)
        self.logger.debug("Ordered %d rules.", len(ordered))
        return ordered

    def _save(self) -> None:
        """Write every decision to the review file."""
        self.file.write(self.ledger.saved())
        self.logger.debug("Saved the decisions.")

    def _decide(self, rule: ExtractedRule, status: DecisionStatus, edited: Optional[str] = None) -> None:
        """Record one decision and save it at once.

        Args:
            rule (ExtractedRule): The rule.
            status (DecisionStatus): The decision.
            edited (Optional[str]): The new statement of an edit.
        """
        self.ledger.decide(rule, status, edited)
        self._save()
        self.logger.info("Decided %s as %s.", rule.id, status.value)

    def _confirm_group(self, rule: ExtractedRule, rules: Sequence[ExtractedRule]) -> None:
        """Confirm every undecided rule of the group of a rule that has no conflict.

        Args:
            rule (ExtractedRule): The rule the key was typed on.
            rules (Sequence[ExtractedRule]): Every rule.
        """
        group = self.view.group_of(rule)
        count = 0
        for other in rules:
            if self.view.group_of(other) == group and not self.ledger.is_decided(other) and not other.conflicts_with:
                self.ledger.decide(other, DecisionStatus.CONFIRMED)
                count += 1
        self._save()
        self.logger.info("Confirmed %d rules of the group %s.", count, group.value)

    def _ask_rule(self, rule: ExtractedRule, rules: Sequence[ExtractedRule]) -> ReviewAction:
        """Ask about one rule until a key settles it.

        Args:
            rule (ExtractedRule): The rule.
            rules (Sequence[ExtractedRule]): Every rule.

        Returns:
            ReviewAction: ``SKIP`` once the rule is handled or left, ``SUMMARY`` or ``QUIT``.
        """
        while True:
            key = ChoicePrompt(
                self.console,
                self.QUESTION.format(rule_id=rule.id),
                self.ANSWER_FROM,
                list(self.KEYS),
                self.DEFAULT_KEY,
            ).ask()
            action = self.KEYS[key]
            self.logger.debug("Took the action %s for %s.", action.value, rule.id)
            match action:
                case ReviewAction.CONFIRM:
                    self._decide(rule, DecisionStatus.CONFIRMED)
                case ReviewAction.REJECT:
                    self._decide(rule, DecisionStatus.REJECTED)
                case ReviewAction.EDIT:
                    statement = StatementPrompt(self.console, rule.id).ask()
                    self._decide(rule, DecisionStatus.EDITED, statement)
                case ReviewAction.CONFIRM_GROUP:
                    self._confirm_group(rule, rules)
                case ReviewAction.DETAILS:
                    self.view.details(rule)
                    continue
                case ReviewAction.SUMMARY | ReviewAction.QUIT:
                    return action
                case _:
                    self.logger.debug("Left %s undecided.", rule.id)
            return ReviewAction.SKIP

    ############################
    # Publicly Exposed Methods #
    ############################

    def ask(self, rules: Sequence[ExtractedRule]) -> ReviewAction:
        """Ask about every undecided rule, then about every unresolved conflict.

        Args:
            rules (Sequence[ExtractedRule]): The rules to review.

        Returns:
            ReviewAction: ``QUIT`` when the person quits, else ``SUMMARY``.
        """
        for rule in self._ordered(rules):
            if self.ledger.is_decided(rule):
                continue
            action = self._ask_rule(rule, rules)
            if action == ReviewAction.QUIT:
                return action
            if action == ReviewAction.SUMMARY:
                break
        pairs = self.ledger.unresolved_conflicts(rules)
        while pairs:
            for first, second in pairs:
                self.console.line(LineKind.WARNING, self.view.conflict_line(first, second))
            held = {rule_id for pair in pairs for rule_id in pair}
            for rule in self._ordered([rule for rule in rules if rule.id in held]):
                if self.ledger.apply(rule).status == ExtractedRuleStatus.REJECTED:
                    continue
                if not any(rule.id in pair for pair in self.ledger.unresolved_conflicts(rules)):
                    continue
                if self._ask_rule(rule, rules) == ReviewAction.QUIT:
                    return ReviewAction.QUIT
            pairs = self.ledger.unresolved_conflicts(rules)
        self.logger.info("Finished the review of %d rules.", len(rules))
        return ReviewAction.SUMMARY
