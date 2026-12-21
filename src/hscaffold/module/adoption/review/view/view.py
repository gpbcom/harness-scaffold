from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.adoption.review.enums import ReviewGroup
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule


class ReviewView:
    """Print the rule review screen S-F2-02 in the terminal, through the console.

    Attributes:
        UNENFORCED (ClassVar[str]): The marker of a rule no tool enforces.
        ENFORCED (ClassVar[str]): The words before the enforcers of an enforced rule.
        PROPOSED (ClassVar[str]): The marker of an inferred rule nobody decided on.
        EMPTY_LINE (ClassVar[str]): The sentence written when no rule was found.
        GROUP_ORDER (ClassVar[Tuple[ReviewGroup, ...]]): The groups, in the order they are shown.
        GROUP_TITLES (ClassVar[Dict[ReviewGroup, str]]): The title of each group.
        HELP_LINE (ClassVar[str]): The keys of the review.
        CONFLICT_LINE (ClassVar[str]): The sentence about two rules that contradict each other.
        WAITING_LINE (ClassVar[str]): The sentence written when the review cannot run.
        UNDECIDED_LINE (ClassVar[str]): The warning about rules left undecided.
        MORE_FILES (ClassVar[str]): The words after the first two citations when there are more.
        UNKNOWN (ClassVar[str]): The citation of a rule known by its id only.
        console (TerminalConsole): The console the view writes through.
        logger (Logger): The logger of the view.

    Notes:
        - It writes through the console and reads nothing.
        - Every marker is a word, kept with ``NO_COLOR`` and in plain output.
        - **An inferred rule shows ``(Proposed)`` until it is confirmed** (BR-F2-03).
    """

    UNENFORCED: ClassVar[str] = "[unenforced]"
    ENFORCED: ClassVar[str] = "enforced by"
    PROPOSED: ClassVar[str] = "(Proposed)"
    EMPTY_LINE: ClassVar[str] = "No rule was found. The harness will be installed with the rules of its language packs."
    GROUP_ORDER: ClassVar[Tuple[ReviewGroup, ...]] = (
        ReviewGroup.AI_TOOL,
        ReviewGroup.LINTER,
        ReviewGroup.PIPELINE,
        ReviewGroup.INFERRED,
    )
    GROUP_TITLES: ClassVar[Dict[ReviewGroup, str]] = {
        ReviewGroup.AI_TOOL: "CLAUDE.md and AI tool files",
        ReviewGroup.LINTER: "Linter and formatter",
        ReviewGroup.PIPELINE: "CI, hooks, owners",
        ReviewGroup.INFERRED: "Inferred (Proposed)",
    }
    HELP_LINE: ClassVar[str] = (
        "[c] confirm  [e] edit  [r] reject  [a] confirm group  [d] details  [n] next  [s] summary  [q] save and quit"
    )
    CONFLICT_LINE: ClassVar[str] = (
        "Conflict: {first} ({first_citation}) and {second} ({second_citation}). Decide before continuing."
    )
    WAITING_LINE: ClassVar[str] = (
        '{confirmed} rules confirmed, {waiting} waiting for review. Run "hscaffold adopt" in a terminal to review them.'
    )
    UNDECIDED_LINE: ClassVar[str] = "{waiting} rules wait for review and will not be installed."
    MORE_FILES: ClassVar[str] = " and {count} more files"
    UNKNOWN: ClassVar[str] = "unknown"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (TerminalConsole): The console to write through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _decided(self, rule: ExtractedRule) -> bool:
        """Tell whether a rule was confirmed, edited or rejected.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            bool: True when the rule is no longer waiting.
        """
        return rule.status in (
            ExtractedRuleStatus.CONFIRMED,
            ExtractedRuleStatus.EDITED,
            ExtractedRuleStatus.REJECTED,
        )

    def _word(self, rule: ExtractedRule) -> str:
        """Word the status of a rule.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: ``confirmed``, ``edited``, ``rejected`` or ``waiting``.
        """
        match rule.status:
            case ExtractedRuleStatus.CONFIRMED:
                return "confirmed"
            case ExtractedRuleStatus.EDITED:
                return "edited"
            case ExtractedRuleStatus.REJECTED:
                return "rejected"
            case _:
                return "waiting"

    def _marker(self, rule: ExtractedRule) -> str:
        """Give the check box of a rule.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: ``(x)`` when confirmed or edited, ``[-]`` when rejected, else ``[ ]``.
        """
        match rule.status:
            case ExtractedRuleStatus.CONFIRMED | ExtractedRuleStatus.EDITED:
                return "(x)"
            case ExtractedRuleStatus.REJECTED:
                return "[-]"
            case _:
                return "[ ]"

    def _source_text(self, path: str, line: Optional[int]) -> str:
        """Word one source place.

        Args:
            path (str): The path of the source.
            line (Optional[int]): The first line, when there is one.

        Returns:
            str: ``path:line``, or ``path`` without a line.
        """
        return f"{path}:{line}" if line is not None else path

    def _counts(self, rules: Sequence[ExtractedRule], conflicts: Sequence[Tuple[str, str]]) -> str:
        """Build the count line.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            conflicts (Sequence[Tuple[str, str]]): The pairs of ids in conflict.

        Returns:
            str: The number of rules by decision, the unenforced ones and the conflicts.
        """
        words = [self._word(rule) for rule in rules]
        unenforced = sum(1 for rule in rules if not rule.enforced)
        self.logger.debug("Counted %d rules, %d unenforced.", len(rules), unenforced)
        return (
            f"{len(rules)} rules: {words.count('confirmed')} confirmed, {words.count('edited')} edited, "
            f"{words.count('rejected')} rejected, {words.count('waiting')} waiting.   "
            f"Unenforced: {unenforced}.   Conflicts: {len(conflicts)}."
        )

    def _show_conflicts(self, rules: Sequence[ExtractedRule], conflicts: Sequence[Tuple[str, str]]) -> None:
        """Write one warning per conflict whose two rules are known.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            conflicts (Sequence[Tuple[str, str]]): The pairs of ids in conflict.
        """
        by_id = {rule.id: rule for rule in rules}
        for first_id, second_id in conflicts:
            if first_id in by_id and second_id in by_id:
                self.console.line(LineKind.WARNING, self.conflict_line(by_id[first_id], by_id[second_id]))
            else:
                self.logger.warning("Skipped the conflict of %s and %s, one rule is unknown.", first_id, second_id)

    def _write_help(self) -> None:
        """Write the help line with its spacing, wrapped only when the terminal is narrower than it."""
        width = self.console.probe.width()
        if width is not None and len(self.HELP_LINE) > width:
            self.console.text(self.HELP_LINE)
        else:
            self.console.write(self.HELP_LINE)
        self.logger.debug("Wrote the help line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def group_of(self, rule: ExtractedRule) -> ReviewGroup:
        """Give the group a rule is reviewed in.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            ReviewGroup: The group of the origin of the rule.
        """
        match rule.origin:
            case ExtractedRuleOrigin.INSTRUCTION:
                return ReviewGroup.AI_TOOL
            case ExtractedRuleOrigin.LINTER:
                return ReviewGroup.LINTER
            case (
                ExtractedRuleOrigin.CI
                | ExtractedRuleOrigin.HOOK
                | ExtractedRuleOrigin.CODEOWNERS
                | ExtractedRuleOrigin.BRANCH_PROTECTION
            ):
                return ReviewGroup.PIPELINE
            case ExtractedRuleOrigin.INFERRED:
                return ReviewGroup.INFERRED

    def citation(self, rule: ExtractedRule) -> str:
        """Word where a rule comes from.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: The first two sources as ``path:line``, then the number of other files.
        """
        places = [self._source_text(source.path, source.line_start) for source in rule.sources]
        text = ", ".join(places[:2])
        if len(places) > 2:
            text += self.MORE_FILES.format(count=len(places) - 2)
        self.logger.debug("Worded %d sources of %s.", len(places), rule.id)
        return text

    def row(self, rule: ExtractedRule) -> str:
        """Build the one line of a rule.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: The marker, id, statement, citation, enforcement and status word.
        """
        parts: List[str] = [self._marker(rule), rule.id]
        if rule.origin == ExtractedRuleOrigin.INFERRED and rule.status not in (
            ExtractedRuleStatus.CONFIRMED,
            ExtractedRuleStatus.EDITED,
        ):
            parts.append(self.PROPOSED)
        parts.append(rule.statement)
        parts.append(self.citation(rule))
        parts.append(self.UNENFORCED if not rule.enforced else f"{self.ENFORCED} {', '.join(rule.enforcers)}")
        parts.append(self._word(rule))
        self.logger.debug("Built the row of %s.", rule.id)
        return "  ".join(parts)

    def conflict_line(self, first: Union[ExtractedRule, str], second: Union[ExtractedRule, str]) -> str:
        """Word a conflict between two rules.

        Args:
            first (Union[ExtractedRule, str]): The first rule, or its id when the rule is not at hand.
            second (Union[ExtractedRule, str]): The second rule, or its id when the rule is not at hand.

        Returns:
            str: The conflict sentence with both ids and citations, ``unknown`` for the citation of an id alone.
        """
        return self.CONFLICT_LINE.format(
            first=first if isinstance(first, str) else first.id,
            first_citation=self.UNKNOWN if isinstance(first, str) else self.citation(first),
            second=second if isinstance(second, str) else second.id,
            second_citation=self.UNKNOWN if isinstance(second, str) else self.citation(second),
        )

    def waiting_line(self, confirmed: int, waiting_items: int) -> str:
        """Word that the review waits for a terminal.

        Args:
            confirmed (int): The number of confirmed rules.
            waiting_items (int): The number of items waiting for review.

        Returns:
            str: The waiting sentence.
        """
        return self.WAITING_LINE.format(confirmed=confirmed, waiting=waiting_items)

    def show(self, rules: Sequence[ExtractedRule], conflicts: Sequence[Tuple[str, str]]) -> None:
        """Write the review screen.

        Args:
            rules (Sequence[ExtractedRule]): The rules to review.
            conflicts (Sequence[Tuple[str, str]]): The pairs of ids in conflict.
        """
        if not rules:
            self.console.text(self.EMPTY_LINE)
            self.logger.info("Showed the empty review.")
            return
        self.console.text(self._counts(rules, conflicts))
        for group in self.GROUP_ORDER:
            members = [rule for rule in rules if self.group_of(rule) == group]
            if not members:
                continue
            self.console.text(f"Group: {self.GROUP_TITLES[group]} ({len(members)})")
            for rule in members:
                self.console.text(self.row(rule))
        self._show_conflicts(rules, conflicts)
        self._write_help()
        self.logger.info("Showed the review of %d rules and %d conflicts.", len(rules), len(conflicts))

    def details(self, rule: ExtractedRule) -> None:
        """Write everything known about one rule.

        Args:
            rule (ExtractedRule): The rule.
        """
        self.console.text(self.row(rule))
        for source in rule.sources:
            parts = [self._source_text(source.path, source.line_start), source.kind.value]
            if source.setting:
                parts.append(source.setting)
            if source.excerpt:
                parts.append(source.excerpt)
            parts.append(f"read by {source.read_by}")
            self.console.text("Source: " + "  ".join(parts))
        for enforcer in rule.enforcers:
            self.console.text(f"Enforcer: {enforcer}")
        if rule.original_statement:
            self.console.text(f"Original: {rule.original_statement}")
        self.logger.info("Showed the details of %s.", rule.id)

    def summary(self, rules: Sequence[ExtractedRule], conflicts: Sequence[Tuple[str, str]]) -> None:
        """Write the counts, and a warning when rules are still undecided.

        Args:
            rules (Sequence[ExtractedRule]): The rules.
            conflicts (Sequence[Tuple[str, str]]): The pairs of ids in conflict.
        """
        self.console.text(self._counts(rules, conflicts))
        waiting = sum(1 for rule in rules if not self._decided(rule))
        if waiting:
            self.console.line(LineKind.WARNING, self.UNDECIDED_LINE.format(waiting=waiting))
        self.logger.info("Showed the summary of %d rules, %d waiting.", len(rules), waiting)
