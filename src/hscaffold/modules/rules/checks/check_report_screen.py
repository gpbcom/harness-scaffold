from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.models.rules.entries.entry import RuleEntry
from hscaffold.models.rules.enums import FindingKind
from hscaffold.models.rules.reports.report import RuleReport
from hscaffold.terminal.consoles.console import TerminalConsole


class RuleReportScreen:
    """Prints the report of the check of the rules, as S-F7-01 draws it, through the terminal console only.

    Attributes:
        COMMAND (ClassVar[str]): The command named in the header.
        EMPTY (ClassVar[str]): The last line when the index holds no rule.
        DONE (ClassVar[str]): The last line when every rule is enforced.
        FAILED (ClassVar[str]): The last line when the check found gaps.
        INDEX_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding listed under the index.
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
    INDEX_KINDS: ClassVar[Tuple[FindingKind, ...]] = (
        FindingKind.STATEMENT_TOO_LONG,
        FindingKind.PAGE_UNLISTED,
        FindingKind.ENTRY_UNKNOWN,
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
        names = [
            f"{item.kind.value} {item.path}" if item.path in missing else item.kind.value
            for item in report.registry.enforcers(entry.id)
        ]
        self.logger.debug("The rule %s has %d enforcers.", entry.id, len(names))
        return ", ".join(names) if names else "none"

    def _verdict(self, report: RuleReport, entry: RuleEntry) -> str:
        """Write the verdict of one rule.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule.

        Returns:
            str: ``retired``, ``ok``, or ``FAIL`` and the words of its findings.
        """
        if entry.retired:
            return "retired"
        words = [finding.kind.words for finding in report.findings_of(entry.id) if finding.kind not in self.INDEX_KINDS]
        self.logger.debug("The rule %s has %d failing findings.", entry.id, len(words))
        return f"FAIL {', '.join(words)}" if words else "ok"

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
        if not report.entries:
            self.console.text(self.EMPTY)
        elif report.passed:
            self.console.text(self.DONE.format(count=len(report.entries)))
        else:
            self.console.text(self.FAILED.format(rules=len(report.findings) - len(indexed), index=len(indexed)))
        self.logger.info("Printed the report of %d rules.", len(report.entries))
