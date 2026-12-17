from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding


class SpecCheckReport:
    """The report of the specification check, written through the terminal console.

    Attributes:
        ORDER (ClassVar[Tuple[SpecCheckName, ...]]): The checks, in the order of the count line.
        WIDTH_COLS_MIN (ClassVar[int]): The width under which a plain finding goes below its page.
        console (TerminalConsole): The writer of every line.
        logger (Logger): Logger of the report.

    Notes:
        - The report sorts nothing: it prints the findings in the order it is given them.
    """

    ORDER: ClassVar[Tuple[SpecCheckName, ...]] = (
        SpecCheckName.SECTIONS,
        SpecCheckName.IDS,
        SpecCheckName.LINKS,
        SpecCheckName.NAVIGATION,
        SpecCheckName.FLOWCHARTS,
    )
    WIDTH_COLS_MIN: ClassVar[int] = 80

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the report.

        Args:
            console (TerminalConsole): The console every line is written to.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _finding_line(self, finding: SpecFinding) -> str:
        """Build the line of one finding.

        Args:
            finding (SpecFinding): The finding.

        Returns:
            str: The line, with its columns kept.
        """
        return f"  line {finding.line:<5}{finding.check.value:<12}{finding.message}"

    def _write_plain(self, findings: Sequence[SpecFinding]) -> None:
        """Write one ``FAIL`` line per finding, the page apart on a narrow terminal.

        Args:
            findings (Sequence[SpecFinding]): The findings.
        """
        width = self.console.probe.width()
        narrow = width is not None and width < self.WIDTH_COLS_MIN
        self.logger.debug("Writing %d plain findings, narrow: %s.", len(findings), narrow)
        for finding in findings:
            if narrow:
                self.console.write(f"FAIL  {finding.page}")
                self.console.write(self._finding_line(finding))
            else:
                self.console.write(
                    f"FAIL  {finding.page}  line {finding.line}  {finding.check.value}  {finding.message}"
                )

    def _write_rich(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None:
        """Write the header, the findings by page, the counts and the result.

        Args:
            folder (str): The folder checked.
            page_count (int): The number of pages checked.
            kind_count (int): The number of page kinds.
            findings (Sequence[SpecFinding]): The findings.
        """
        self.logger.debug("Writing the rich report of %s.", folder)
        theme = self.console.theme
        icon = theme.command_icon("spec")
        self.console.text(f"{icon} Checking {folder}  {page_count} pages, {kind_count} kinds", ThemeRole.ACCENT)
        failed = theme.icon(LineKind.FAILED)
        previous: Optional[str] = None
        pages: List[str] = []
        for finding in findings:
            if finding.page != previous:
                self.console.text(f"{failed} FAIL  {finding.page}", ThemeRole.ERROR)
                previous = finding.page
                if finding.page not in pages:
                    pages.append(finding.page)
            self.console.write(self._finding_line(finding))
        if not findings:
            done = theme.icon(LineKind.DONE)
            self.console.text(f"{done} Result   ok: {page_count} pages, no breach. Exit code 0.", ThemeRole.SUCCESS)
            return
        counts = "   ".join(
            f"{name.value} {sum(1 for finding in findings if finding.check == name)}" for name in self.ORDER
        )
        self.console.write(f"Checks   {counts}")
        breaches = len(findings)
        noun = "breach" if breaches == 1 else "breaches"
        page_noun = "page" if len(pages) == 1 else "pages"
        self.console.text(
            f"{failed} Result   FAIL: {breaches} {noun} in {len(pages)} {page_noun}. Exit code 1.",
            ThemeRole.ERROR,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None:
        """Write the report of one check.

        Args:
            folder (str): The folder checked.
            page_count (int): The number of pages checked.
            kind_count (int): The number of page kinds.
            findings (Sequence[SpecFinding]): The findings, sorted, printed in that order.

        Notes:
            - Plain mode writes nothing when there is no finding.
        """
        self.logger.info("Checked %d pages in %d kinds, found %d breaches.", page_count, kind_count, len(findings))
        if self.console.probe.is_plain():
            self._write_plain(findings)
            return
        self._write_rich(folder, page_count, kind_count, findings)
