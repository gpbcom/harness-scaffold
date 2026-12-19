from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.result.result import ScanResult


class ScanView(TerminalView[ScanResult]):
    """Print what a scan found and what will be read for rules, through the terminal kit.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command, written in the header.
        STEP (ClassVar[str]): The step of the adoption the screen is.
        NONE (ClassVar[str]): The value of a part where nothing was found.
        NOT_SCANNED (ClassVar[str]): The value of a part that was not scanned and found nothing.
        PLAIN_GIT (ClassVar[str]): The name of a Git host that no adapter claims.
        PROTECTION (ClassVar[str]): The value of the branch protection row.
        TABLE_HEADERS (ClassVar[Tuple[str, str]]): The two column headers of the tables.
        RULES_TITLE (ClassVar[str]): The title of the section of what will be read for rules.
        GAPS_TITLE (ClassVar[str]): The title of the section of what was not read.
        SCANNED_LINE (ClassVar[str]): The sentence that says what was scanned.
        logger (Logger): The logger of the view.

    Notes:
        - Nothing is printed but through the console.
        - **The view decides nothing about the project**: it only words what the result holds.
    """

    COMMAND: ClassVar[str] = "adopt"
    STEP: ClassVar[str] = "[1/4 Scan]"
    NONE: ClassVar[str] = "none"
    NOT_SCANNED: ClassVar[str] = "not scanned"
    PLAIN_GIT: ClassVar[str] = "plain Git"
    PROTECTION: ClassVar[str] = "skipped, the scan makes no network call"
    TABLE_HEADERS: ClassVar[Tuple[str, str]] = ("Found", "Value")
    RULES_TITLE: ClassVar[str] = "Will be read for rules"
    GAPS_TITLE: ClassVar[str] = "Not read"
    SCANNED_LINE: ClassVar[str] = "Scanned {root} in {duration:.1f} s. Nothing was written."

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to print through, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_not_scanned(self, result: ScanResult, parts: Sequence[ScanPart]) -> bool:
        """Tell whether a gap says that one of the parts was not scanned.

        Args:
            result (ScanResult): The scan result.
            parts (Sequence[ScanPart]): The parts the row depends on.

        Returns:
            bool: True when a ``NOT_SCANNED`` gap names one of the parts.
        """
        return any(gap.kind == GapKind.NOT_SCANNED and gap.part in parts for gap in result.gaps)

    def _empty(self, result: ScanResult, parts: Sequence[ScanPart]) -> str:
        """Word a part where nothing was found.

        Args:
            result (ScanResult): The scan result.
            parts (Sequence[ScanPart]): The parts the row depends on.

        Returns:
            str: ``not scanned`` when a gap says so, else ``none``.
        """
        return self.NOT_SCANNED if self._is_not_scanned(result, parts) else self.NONE

    def _path(self, finding: FileFinding) -> str:
        """Word one path, a folder with its number of files.

        Args:
            finding (FileFinding): The finding.

        Returns:
            str: The path with forward slashes, ``<path>/ (<n> files)`` for a folder.
        """
        path = finding.path.replace("\\", "/")
        self.logger.debug("Worded a path of %d files.", finding.file_count)
        if path.endswith("/") or finding.file_count > 1:
            return f"{path.rstrip('/')}/ ({finding.file_count} files)"
        return path

    def _files(self, findings: Sequence[FileFinding], empty: str) -> str:
        """Word several paths, each once.

        Args:
            findings (Sequence[FileFinding]): The findings.
            empty (str): The value when there is none.

        Returns:
            str: The paths joined by a comma, or ``empty``.
        """
        paths: List[str] = []
        for finding in findings:
            path = self._path(finding)
            if path not in paths:
                paths.append(path)
        self.logger.debug("Worded %d paths.", len(paths))
        return ", ".join(paths) if paths else empty

    def _languages(self, result: ScanResult) -> str:
        """Word the languages.

        Args:
            result (ScanResult): The scan result.

        Returns:
            str: ``<name> (<manager>)`` or ``<name>`` for each language.
        """
        names = [
            f"{language.name} ({language.package_manager})" if language.package_manager else language.name
            for language in result.languages
        ]
        self.logger.debug("Worded %d languages.", len(names))
        return ", ".join(names) if names else self._empty(result, [ScanPart.LANGUAGE])

    def _host(self, result: ScanResult) -> str:
        """Word the Git host.

        Args:
            result (ScanResult): The scan result.

        Returns:
            str: The adapter and the remote, ``plain Git`` when no adapter claims it, or the empty value.
        """
        host = result.host
        if host is None:
            return self._empty(result, [ScanPart.GIT_HOST])
        name = host.adapter_name if host.adapter_name else self.PLAIN_GIT
        self.logger.debug("Worded the Git host as %s.", name)
        if host.remote:
            return f"{name} ({host.remote}: {host.address})"
        return name

    def _gui(self, result: ScanResult) -> str:
        """Word the front ends.

        Args:
            result (ScanResult): The scan result.

        Returns:
            str: The number of front ends.
        """
        count = len(result.front_ends)
        self.logger.debug("Worded %d front ends.", count)
        return f"yes, {count} front end" if count == 1 else f"yes, {count} front ends"

    def _rows(self, result: ScanResult) -> List[Tuple[str, str]]:
        """Build the rows of what was found.

        Args:
            result (ScanResult): The scan result.

        Returns:
            List[Tuple[str, str]]: The label and the value of each row, the GUI row only with a front end.
        """
        ai_files = [file for tool in result.ai_tools for file in tool.files]
        ci_parts = [ScanPart.CI, ScanPart.GIT_HOST]
        rows = [
            ("Languages", self._languages(result)),
            ("Git host", self._host(result)),
            ("CI", self._files(result.ci_files, self._empty(result, ci_parts))),
            ("Hooks", self._files(result.hooks, self._empty(result, [ScanPart.HOOK]))),
            ("Code owners", self._files(result.code_owners, self._empty(result, [ScanPart.CODE_OWNER]))),
            ("AI tool files", self._files(ai_files, self._empty(result, [ScanPart.AI_TOOL]))),
            ("Specifications", ", ".join(result.specifications) if result.specifications else self.NONE),
        ]
        if result.front_ends:
            rows.append(("GUI", self._gui(result)))
        self.logger.debug("Built %d rows.", len(rows))
        return rows

    def _read_rows(self, result: ScanResult) -> List[Tuple[str, str]]:
        """Build the rows of what will be read for rules.

        Args:
            result (ScanResult): The scan result.

        Returns:
            List[Tuple[str, str]]: The label and the value of each row.
        """
        ai_files = [file for tool in result.ai_tools for file in tool.files]
        configs: List[str] = []
        for language in result.languages:
            configs.extend(path for path in language.config_files if path not in configs)
        others = len(result.ci_files) + len(result.hooks) + len(result.code_owners)
        rows = [
            ("AI tool instructions", f"{len(result.ai_tools)} tools, {len(ai_files)} files" if ai_files else self.NONE),
            ("Linter and formatter", ", ".join(configs) if configs else self.NONE),
            ("CI, hooks, owners", f"{others} files" if others else self.NONE),
            ("Branch protection", self.PROTECTION),
        ]
        self.logger.debug("Built %d rules rows.", len(rows))
        return rows

    def _gap_text(self, gap: ScanGap) -> str:
        """Word one gap.

        Args:
            gap (ScanGap): The gap.

        Returns:
            str: ``<subject>: <reason>``, with ``not scanned:`` before the reason of a not scanned part.
        """
        prefix = "not scanned: " if gap.kind == GapKind.NOT_SCANNED else ""
        self.logger.debug("Worded a %s gap.", gap.kind.value)
        return f"{gap.subject}: {prefix}{gap.reason}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: ScanResult) -> None:
        """Print the header, what was found, what will be read for rules and what was not read.

        Args:
            shown (ScanResult): The scan result to print.
        """
        root = PurePosixPath(shown.root.as_posix())
        self.console.header(self.COMMAND, f"{root.name}  {self.STEP}")
        self.console.text(self.SCANNED_LINE.format(root=root.as_posix(), duration=shown.duration_s))
        self.console.table(self._rows(shown), self.TABLE_HEADERS)
        self.console.text(self.RULES_TITLE)
        self.console.table(self._read_rows(shown), self.TABLE_HEADERS)
        if shown.gaps:
            self.console.text(self.GAPS_TITLE)
            for gap in shown.gaps:
                self.console.line(LineKind.WARNING, self._gap_text(gap))
        self.logger.info("Showed the scan of %s with %d gaps.", root, len(shown.gaps))
