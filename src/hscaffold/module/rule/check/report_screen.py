from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.report.report import RuleReport


class RuleReportScreen:
    """Prints the report of the check of the rules, as S-F7-01 draws it, through the terminal console only.

    Attributes:
        COMMAND (ClassVar[str]): The command named in the header.
        EMPTY (ClassVar[str]): The last line when the index holds no rule.
        DONE (ClassVar[str]): The last line when every rule is enforced.
        FAILED (ClassVar[str]): The last line when the check found gaps.
        ASK (ClassVar[str]): The verdict of a rule that has a question.
        QUESTION (ClassVar[str]): The end of the last line for one question.
        QUESTIONS (ClassVar[str]): The end of the last line for several questions.
        INDEX_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding listed under the index.
        PROOF_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding that name a file under the table.
        HEADERS (ClassVar[Tuple[str, str, str]]): The column headers of the table.
        console (TerminalConsole): The console that writes.
        logger (Logger): The logger of the class.

    Notes:
        - Every verdict is a word, so that colour is never the only signal.
        - The table is written as padded lines, because the console's table has two columns only.
    """

    COMMAND: ClassVar[str] = "rule check"
    EMPTY: ClassVar[str] = "No rules in the index. Add one with hscaffold rule new."
    DONE: ClassVar[str] = "All {count} rules are enforced."
    FAILED: ClassVar[str] = "{rules} findings in rules, {index} in the index. Exit code 1."
    ASK: ClassVar[str] = "ASK no examples, add them?"
    QUESTION: ClassVar[str] = " 1 question."
    QUESTIONS: ClassVar[str] = " {count} questions."
    INDEX_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.STATEMENT_TOO_LONG,
        FindingKind.PAGE_UNLISTED,
        FindingKind.ENTRY_UNKNOWN,
    )
    PROOF_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.BROKEN_EXAMPLE_PASSES,
        FindingKind.CLEAN_EXAMPLE_FLAGGED,
        FindingKind.ENFORCER_UNRUNNABLE,
    )
    HEADERS: ClassVar[Tuple[str, str, str]] = ("RULE", "ENFORCERS", "VERDICT")

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (Optional[TerminalConsole]): The console to write to, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _enforcers(self, report: RuleReport, entry: RuleEntry) -> str:
        """Write the enforcer kinds of one rule.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule.

        Returns:
            str: The kinds joined by ``, ``, a kind whose path is not found followed by it, or ``none``.
        """
        missing = {
            finding.subject for finding in report.findings_of(entry.id) if finding.kind == FindingKind.PATH_NOT_FOUND
        }
        definition = report.definition_of(entry.id)
        enforcers = [*report.registry.enforcers(entry.id), *(definition.enforcers if definition else [])]
        names = [f"{item.kind.value} {item.path}" if item.path in missing else item.kind.value for item in enforcers]
        self.logger.debug("The rule %s has %d enforcers.", entry.id, len(names))
        return ", ".join(names) if names else "none"

    def _verdict(self, report: RuleReport, entry: RuleEntry) -> str:
        """Write the verdict of one rule.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule.

        Returns:
            str: ``retired``, ``FAIL`` and the words of its findings, ``ASK`` or ``ok``.
        """
        if entry.retired:
            return "retired"
        words = [finding.kind.words for finding in report.findings_of(entry.id) if finding.kind not in self.INDEX_KINDS]
        self.logger.debug("The rule %s has %d failing findings.", entry.id, len(words))
        if words:
            return f"FAIL {', '.join(words)}"
        if report.questions_of(entry.id):
            return self.ASK
        return "ok"

    def _index_line(self, kind: FindingKind, rule_id: Optional[str], subject: Optional[str]) -> str:
        """Write the line of one finding under the index.

        Args:
            kind (FindingKind): The kind of the finding.
            rule_id (Optional[str]): The rule concerned.
            subject (Optional[str]): What the finding names.

        Returns:
            str: The line.
        """
        match kind:
            case FindingKind.STATEMENT_TOO_LONG:
                return f"Index  {rule_id}: {subject}  FAIL"
            case FindingKind.PAGE_UNLISTED:
                return f"Index  {rule_id}: page {subject} is not in the index  FAIL"
            case _:
                return f"Index  {rule_id}: registry entry for a rule not in the index  FAIL"

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(self, report: RuleReport, project: str) -> None:
        """Print the report.

        Args:
            report (RuleReport): The report to print.
            project (str): The name of the project.

        Notes:
            - Everything goes through the console, in the order of S-F7-01.
        """
        self.console.header(self.COMMAND, f"project: {project}")
        self.console.text(
            f"Rules  {len(report.entries)} in the index, {report.page_count} pages, registry {report.registry_path}"
        )
        rows: List[Tuple[str, str, str]] = [
            (entry.id, self._enforcers(report, entry), self._verdict(report, entry)) for entry in report.entries
        ]
        if rows:
            table = [self.HEADERS, *rows]
            first = max(len(row[0]) for row in table)
            second = max(len(row[1]) for row in table)
            for row in table:
                self.console.text(f"{row[0].ljust(first)}  {row[1].ljust(second)}  {row[2]}".rstrip())
        indexed = [finding for finding in report.findings if finding.kind in self.INDEX_KINDS]
        for finding in indexed:
            self.console.text(self._index_line(finding.kind, finding.rule_id, finding.subject))
        for finding in report.findings:
            if finding.kind in self.PROOF_KINDS:
                self.console.text(f"Proof  {finding.rule_id}: {finding.kind.words}: {finding.subject}  FAIL")
        count = len(report.questions)
        ending = "" if not count else self.QUESTION if count == 1 else self.QUESTIONS.format(count=count)
        if not report.entries:
            self.console.text(self.EMPTY)
        elif report.passed:
            self.console.text(self.DONE.format(count=len(report.entries)) + ending)
        else:
            failed = self.FAILED.format(rules=len(report.findings) - len(indexed), index=len(indexed))
            self.console.text(failed + ending)
        self.logger.info("Printed the report of %d rules.", len(report.entries))
