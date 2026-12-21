from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.module.adoption.review.enums import ReviewAction
from hscaffold.model.module.adoption.review.outcome.outcome import ReviewOutcome
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.interaction.interaction import ReviewInteraction
from hscaffold.module.adoption.review.ledger.ledger import ReviewLedger
from hscaffold.module.adoption.review.view.view import ReviewView


class RuleReview:
    """Review the proposed rules, interactively or not, and confirm them (UC-F2-06, REQ-T09-02, BR-F2-03).

    Attributes:
        QUESTION (ClassVar[str]): The question asked after the summary.
        ANSWER_FROM (ClassVar[str]): The file that answers it without a terminal.
        CANCELLED_LINE (ClassVar[str]): The sentence written when the review is cancelled.
        root (Path): The project root.
        console (TerminalConsole): The console to write and read through.
        file (ReviewFile): The review file.
        view (ReviewView): The view of the rules.
        logger (Logger): Logger instance.

    Notes:
        - **A statement is never logged, only counts.**
        - A review file that cannot be read raises ``SEReviewFileError`` and is left untouched.
    """

    QUESTION: ClassVar[str] = "continue to the installation?"
    ANSWER_FROM: ClassVar[str] = ".hscaffold/adoption/review.yaml"
    CANCELLED_LINE: ClassVar[str] = "Review kept in .hscaffold/adoption/review.yaml. Nothing was installed."

    def __init__(self, root: Path, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the review.

        Args:
            root (Path): The project root.
            console (TerminalConsole): The console to write and read through.
            logger (Optional[Logger]): Logger to use, a module logger by default.
        """
        self.root = root
        self.console = console
        self.file = ReviewFile(root)
        self.view = ReviewView(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _applied(self, ledger: ReviewLedger, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """Apply the decisions of the ledger to every rule.

        Args:
            ledger (ReviewLedger): The ledger.
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            List[ExtractedRule]: The rules with their decisions.
        """
        return [ledger.apply(rule) for rule in rules]

    def _unattended(self, ledger: ReviewLedger, rules: Sequence[ExtractedRule]) -> ReviewOutcome:
        """Report what waits, asking nothing and writing no file.

        Args:
            ledger (ReviewLedger): The ledger.
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            ReviewOutcome: The outcome, never cancelled.
        """
        applied = self._applied(ledger, rules)
        by_id = {rule.id: rule for rule in applied}
        for first, second in ledger.unresolved_conflicts(applied):
            self.console.line(LineKind.WARNING, self.view.conflict_line(by_id[first], by_id[second]))
        accepted = ledger.accepted(applied)
        waiting = ledger.waiting(applied)
        self.console.line(LineKind.INFORMATION, self.view.waiting_line(len(accepted), waiting))
        self.logger.info(
            "Reviewed %d rules without a terminal: %d accepted, %d waiting.", len(applied), len(accepted), waiting
        )
        return ReviewOutcome(rules=applied, accepted=accepted, waiting_items=waiting, cancelled=False)

    def _cancelled(self, ledger: ReviewLedger, rules: Sequence[ExtractedRule]) -> ReviewOutcome:
        """Keep the review file and report that nothing is installed.

        Args:
            ledger (ReviewLedger): The ledger.
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            ReviewOutcome: The outcome, cancelled and with no accepted rule.
        """
        applied = self._applied(ledger, rules)
        self.console.text(self.CANCELLED_LINE)
        self.logger.warning("The review of %d rules was cancelled.", len(applied))
        return ReviewOutcome(rules=applied, accepted=[], waiting_items=ledger.waiting(applied), cancelled=True)

    def _interactive(self, ledger: ReviewLedger, rules: Sequence[ExtractedRule]) -> ReviewOutcome:
        """Ask about the rules, show the summary and ask to continue.

        Args:
            ledger (ReviewLedger): The ledger.
            rules (Sequence[ExtractedRule]): The rules.

        Returns:
            ReviewOutcome: The outcome of the review.
        """
        applied = self._applied(ledger, rules)
        self.view.show(applied, ledger.unresolved_conflicts(applied))
        interaction = ReviewInteraction(self.console, self.view, ledger, self.file)
        if interaction.ask(applied) == ReviewAction.QUIT:
            return self._cancelled(ledger, rules)
        applied = self._applied(ledger, rules)
        self.view.summary(applied, ledger.unresolved_conflicts(applied))
        answer = ConfirmPrompt(self.console, self.QUESTION, self.ANSWER_FROM, default=False).ask()
        if answer != ConfirmAnswer.YES:
            return self._cancelled(ledger, rules)
        accepted = ledger.accepted(applied)
        waiting = ledger.waiting(applied)
        self.logger.info(
            "Confirmed the review of %d rules: %d accepted, %d waiting.", len(applied), len(accepted), waiting
        )
        return ReviewOutcome(rules=applied, accepted=accepted, waiting_items=waiting, cancelled=False)

    ############################
    # Publicly Exposed Methods #
    ############################

    def review(self, rules: Sequence[ExtractedRule]) -> ReviewOutcome:
        """Review the rules and confirm them.

        Args:
            rules (Sequence[ExtractedRule]): The rules found.

        Returns:
            ReviewOutcome: The rules with their decisions, the accepted ones and the waiting count.

        Raises:
            SEReviewFileError: When the review file cannot be read, passed unchanged.
        """
        if not rules:
            self.console.text(ReviewView.EMPTY_LINE)
            self.logger.info("No rule to review.")
            return ReviewOutcome()
        ledger = ReviewLedger(self.file.read())
        if not self.console.probe.is_interactive():
            return self._unattended(ledger, rules)
        return self._interactive(ledger, rules)
