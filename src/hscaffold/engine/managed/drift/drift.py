from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.report import DriftReport


class DriftCheck(TerminalView[DriftReport]):
    """Compare each managed file of one scope with its hash in the manifest, and print the report (S-F3-02).

    Attributes:
        NO_DRIFT (ClassVar[str]): The only line written for a clean report.
        REASONS (ClassVar[Dict[DriftState, str]]): The reason written for each state.
        FIXES (ClassVar[Dict[DriftState, str]]): The fix written after each state.
        root (Path): The scope's root folder.
        expected (Mapping[str, str]): Each managed file's path relative to ``root``, with ``/``, mapped to its hash.
        console (TerminalConsole): The console the report is printed on.
        text_file (TextFile): The hasher of the files' content.
        logger (Logger): The logger of the class.

    Notes:
        - **The check writes nothing**: it creates, changes and deletes no file.
        - Only the files that are keys of ``expected`` are read, so the overrides folder is never read.
        - It opens no network connection and reads no credential or environment variable.
    """

    NO_DRIFT: ClassVar[str] = "No drift."
    REASONS: ClassVar[Dict[DriftState, str]] = {
        DriftState.DRIFTED: "edited by hand",
        DriftState.MISSING: "missing",
        DriftState.UNREADABLE: "unreadable",
    }
    FIXES: ClassVar[Dict[DriftState, str]] = {
        DriftState.DRIFTED: "Move the change to .hscaffold/overrides/, then run hscaffold upgrade.",
        DriftState.MISSING: "Run hscaffold upgrade.",
        DriftState.UNREADABLE: "Make the file readable, then run the check again.",
    }

    def __init__(
        self,
        root: Path,
        expected: Mapping[str, str],
        console: Optional[TerminalConsole] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The scope's root folder.
            expected (Mapping[str, str]): The manifest's path-to-hash mapping.
            console (Optional[TerminalConsole]): The console to print on, or ``None`` for a new one.
            text_file (Optional[TextFile]): The hasher to use, or ``None`` for a new one.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        super().__init__(console)
        self.root = root
        self.expected = expected
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _finding(self, path: str) -> Optional[DriftFinding]:
        """Compare one managed file with its expected hash.

        Args:
            path (str): The file's path relative to the root, with ``/``.

        Returns:
            Optional[DriftFinding]: The finding, or ``None`` when the file is unchanged.
        """
        file = self.root.joinpath(*path.split("/"))
        self.logger.debug("Checking %s.", path)
        if not file.exists():
            return DriftFinding(path=path, state=DriftState.MISSING)
        try:
            actual = self.text_file.digest_of(file)
        except FileNotFoundError:
            return DriftFinding(path=path, state=DriftState.MISSING)
        except OSError as error:
            self.logger.warning("Cannot read %s: %s.", path, type(error).__name__)
            return DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__)
        if actual != self.expected[path]:
            return DriftFinding(path=path, state=DriftState.DRIFTED)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self) -> DriftReport:
        """Compare every managed file with its hash in the manifest.

        Returns:
            DriftReport: The files edited by hand, missing or unreadable, sorted by path.
        """
        findings: List[DriftFinding] = []
        for path in sorted(self.expected):
            finding = self._finding(path)
            if finding is not None:
                findings.append(finding)
        counts = {state: sum(1 for item in findings if item.state == state) for state in DriftState}
        self.logger.info(
            "Checked %d files: %d drifted, %d missing, %d unreadable.",
            len(self.expected),
            counts[DriftState.DRIFTED],
            counts[DriftState.MISSING],
            counts[DriftState.UNREADABLE],
        )
        return DriftReport(findings=findings)

    def display(self, report: DriftReport) -> None:
        """Print a drift report.

        Args:
            report (DriftReport): The report to print.

        Notes:
            - A clean report writes ``No drift.`` and nothing else.
            - Otherwise each finding gets a failed line, then a next-step line with its fix.
            - The exit code is the report's own ``exit_code``.
        """
        if report.is_clean:
            self.console.write(self.NO_DRIFT)
            self.logger.info("Printed a clean drift report.")
            return
        for finding in report.findings:
            text = f"{finding.path}: {self.REASONS[finding.state]}"
            if finding.detail is not None:
                text += f" ({finding.detail})"
            self.console.line(LineKind.FAILED, text)
            self.console.line(LineKind.NEXT_STEP, self.FIXES[finding.state])
        self.logger.info("Printed %d drift findings.", len(report.findings))
