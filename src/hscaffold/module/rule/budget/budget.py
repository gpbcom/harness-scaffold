from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.module.rule.budget.cap.cap import SessionCap
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.rule.flow import RulesFlow


class RuleBudget(RulesFlow):
    """The measure of the bytes every session loads, held against the budget and the tools' caps, and its report.

    Attributes:
        COMMAND (ClassVar[str]): The command the report is printed for.
        TITLE (ClassVar[str]): The title of the report.
        DONE (ClassVar[str]): The last line when everything is within the budget.
        FAILED (ClassVar[str]): The last line when a finding was made.
        LARGEST_COUNT (ClassVar[int]): How many of the largest files are listed when a limit is exceeded.
        SESSION_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds of file of a tool that every session loads.
        TEAM_KINDS (ClassVar[Tuple[ManagedFileKind, ...]]): The kinds of team-owned file that every session loads.
        lookup (AdapterLookup): The lookup of the AI tool adapters.
        text (TextFile): The reader of the files.
        logger (Logger): The logger of the class.

    Notes:
        - The files are the adapters' answer, so that no tool is named here; the team's own files are those of the
          project manifest.
        - **It writes no file and starts no process**, and logs paths, sizes and counts only.
    """

    COMMAND: ClassVar[str] = "rule budget"
    TITLE: ClassVar[str] = "Budget  bytes loaded by every session"
    DONE: ClassVar[str] = "What every session loads is within the budget."
    FAILED: ClassVar[str] = "{count} in the budget. Exit code 1."
    LARGEST_COUNT: ClassVar[int] = 3
    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)
    TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE)

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        lookup: Optional[AdapterLookup] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the budget flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            lookup (Optional[AdapterLookup]): The adapter lookup, a new one when ``None``.
            text (Optional[TextFile]): The file reader, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.lookup = lookup if lookup else AdapterLookup()
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _over(self, size_bytes: int, limit_bytes: int) -> str:
        """Write the subject of a limit that is exceeded.

        Args:
            size_bytes (int): The size measured.
            limit_bytes (int): The limit.

        Returns:
            str: For instance ``13,204 bytes, the limit is 12,000``.
        """
        return f"{size_bytes:,} bytes, the limit is {limit_bytes:,}"

    def _verdict(self, exceeded: bool) -> str:
        """Give the word that ends a line of the report.

        Args:
            exceeded (bool): Whether the limit is exceeded.

        Returns:
            str: ``FAIL`` or ``ok``.
        """
        return "FAIL" if exceeded else "ok"

    def _limit(self, limit_bytes: int, is_default: bool) -> str:
        """Write a limit, marked when it is the default.

        Args:
            limit_bytes (int): The limit.
            is_default (bool): Whether it is the default.

        Returns:
            str: The limit with thousands commas, then `` (default)`` when it is.
        """
        return f"{limit_bytes:,}" + (" (default)" if is_default else "")

    def _reason(self, error: SETextFileUnreadable) -> str:
        """Name why a file could not be read, without quoting any text.

        Args:
            error (SETextFileUnreadable): The refusal, whose cause is the original error.

        Returns:
            str: ``not UTF-8 text`` for a decoding error, else the type name of the cause.
        """
        cause = error.__cause__
        name = type(cause).__name__ if cause is not None else type(error).__name__
        self.logger.debug("A file could not be read: %s.", name)
        if isinstance(cause, UnicodeDecodeError):
            return "not UTF-8 text"
        return name

    def _read_all(self, paths: List[str]) -> Tuple[List[BudgetFile], List[RuleFinding]]:
        """Measure each file, noting those that are missing or unreadable.

        Args:
            paths (List[str]): The project-relative paths, in order.

        Returns:
            Tuple[List[BudgetFile], List[RuleFinding]]: The files measured and the findings about the others.
        """
        files: List[BudgetFile] = []
        findings: List[RuleFinding] = []
        for relative in paths:
            path = self.project_path(relative)
            if not path.is_file():
                self.logger.warning("The file %s is missing.", relative)
                findings.append(RuleFinding(kind=FindingKind.BUDGET_FILE_MISSING, subject=relative, file=relative))
                continue
            try:
                size = self.size_bytes(path)
            except SETextFileUnreadable as error:
                self.logger.warning("The file %s is unreadable.", relative)
                findings.append(
                    RuleFinding(kind=FindingKind.BUDGET_FILE_UNREADABLE, subject=self._reason(error), file=relative)
                )
                continue
            files.append(BudgetFile(path=relative, size_bytes=size))
        self.logger.debug("Measured %d of %d files.", len(files), len(paths))
        return files, findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]:
        """List the files every session loads.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The settings of the rules module.

        Returns:
            List[str]: The project-relative POSIX paths, each once: the index when it exists, then the files of each
                tool, then the team-owned files of the project manifest.
        """
        paths: List[str] = []
        if self.project_path(settings.index_path).is_file():
            paths.append(settings.index_path)
        for adapter in self.lookup.ai_tools(config, AiToolScope.PROJECT, None):
            listed = [
                spec.path for spec in adapter.files(config, AiToolScope.PROJECT) if spec.kind in self.SESSION_KINDS
            ]
            layout = adapter.rule_layout()
            if layout is not None:
                listed.append(layout.PATH)
            for relative in listed:
                if relative not in paths:
                    paths.append(relative)
        manifest = ManifestFile().read(self.root)
        for entry in manifest.team_files if manifest is not None else []:
            if entry.kind in self.TEAM_KINDS and entry.path not in paths:
                paths.append(entry.path)
        self.logger.debug("Listed %d files every session loads.", len(paths))
        return paths

    def size_bytes(self, path: Path) -> int:
        """Count the UTF-8 bytes of a file once its line ends and byte order mark are normalised.

        Args:
            path (Path): The file.

        Returns:
            int: The number of bytes.

        Raises:
            SETextFileUnreadable: If the file cannot be read as UTF-8.
        """
        size = len(self.text.read(path).encode("utf-8"))
        self.logger.debug("Counted %d bytes in %s.", size, path)
        return size

    def caps(self, config: HarnessConfig) -> List[SessionCap]:
        """List the documented session caps of the chosen tools.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[SessionCap]: One cap per tool of the project scope whose layout has one, each tool once, in the
                order of the adapters.
        """
        caps: List[SessionCap] = []
        for adapter in self.lookup.ai_tools(config, AiToolScope.PROJECT, None):
            layout = adapter.rule_layout()
            if layout is None or layout.SESSION_CAP_BYTES is None:
                continue
            if all(cap.tool != adapter.ID for cap in caps):
                caps.append(SessionCap(tool=adapter.ID, path=layout.PATH, cap_bytes=layout.SESSION_CAP_BYTES))
        self.logger.debug("Found %d session caps among the chosen tools.", len(caps))
        return caps

    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure:
        """Measure what every session loads and hold it against the limits and the caps.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The settings of the rules module.

        Returns:
            BudgetMeasure: The files, the limits, the caps and the findings, in order.

        Notes:
            - **Nothing is cut and no file is written**: a project over a cap is only reported.
        """
        files, findings = self._read_all(self.session_files(config, settings))
        limits = settings.budget
        caps = self.caps(config)
        sized = BudgetMeasure(files=files, index_path=settings.index_path, limits=limits, caps=caps)
        if sized.index_exceeded:
            findings.append(
                RuleFinding(
                    kind=FindingKind.BUDGET_INDEX_EXCEEDED,
                    subject=self._over(sized.index_bytes, limits.index_bytes),
                    file=settings.index_path,
                )
            )
        cap = sized.binding_cap
        if sized.session_exceeded and cap is not None:
            largest = sized.largest(1)[0].path
            self.logger.warning(
                "The %d bytes loaded are over the cap of %d bytes, the largest file is %s.",
                sized.session_bytes,
                cap.cap_bytes,
                largest,
            )
            findings.append(
                RuleFinding(
                    kind=FindingKind.BUDGET_CAP_EXCEEDED,
                    subject=f"{sized.session_bytes:,} bytes, the cap of {cap.tool} is {cap.cap_bytes:,}",
                    file=largest,
                )
            )
        elif sized.session_exceeded:
            findings.append(
                RuleFinding(
                    kind=FindingKind.BUDGET_SESSION_EXCEEDED,
                    subject=self._over(sized.session_bytes, limits.session_bytes),
                )
            )
        if limits.raised and limits.reason is None:
            findings.append(
                RuleFinding(kind=FindingKind.BUDGET_REASON_MISSING, subject="rules.budget.reason", file="harness.yaml")
            )
        self.logger.info(
            "Measured %d bytes in %d files with %d findings.", sized.session_bytes, len(files), len(findings)
        )
        return BudgetMeasure(files=files, index_path=settings.index_path, limits=limits, caps=caps, findings=findings)

    def show(self, measure: BudgetMeasure) -> None:
        """Print the measure through the console.

        Args:
            measure (BudgetMeasure): The measure to print.
        """
        limits = measure.limits
        self.console.text("Budget bytes loaded by every session")
        index_limit = self._limit(limits.index_bytes, limits.index_is_default)
        cap = measure.binding_cap
        session_limit = (
            f"{cap.cap_bytes:,} (cap of {cap.tool})"
            if cap is not None
            else self._limit(limits.session_bytes, limits.session_is_default)
        )
        self.console.text(f"index {measure.index_bytes:,} / {index_limit} {self._verdict(measure.index_exceeded)}")
        self.console.text(
            f"all loaded files {measure.session_bytes:,} / {session_limit} {self._verdict(measure.session_exceeded)}"
        )
        if limits.reason is not None:
            self.console.text(f"reason {limits.reason}")
        for finding in measure.findings:
            match finding.kind:
                case FindingKind.BUDGET_REASON_MISSING:
                    self.console.text("raised without rules.budget.reason FAIL")
                case FindingKind.BUDGET_FILE_MISSING:
                    self.console.text(f"missing {finding.file} FAIL")
                case FindingKind.BUDGET_FILE_UNREADABLE:
                    self.console.text(f"unreadable {finding.file}: {finding.subject} FAIL")
                case FindingKind.BUDGET_CAP_EXCEEDED:
                    self.console.text(f"over the cap {finding.file}: {finding.subject} FAIL")
                case _:
                    continue
        if measure.index_exceeded or measure.session_exceeded:
            self.console.text("largest files")
            for file in measure.largest(self.LARGEST_COUNT):
                self.console.text(f"{file.path} {file.size_bytes:,}")
        self.logger.debug("Printed the budget of %d files.", len(measure.files))

    def report(self) -> ExitCode:
        """Measure, print the report and give the exit code.

        Returns:
            ExitCode: ``SUCCESS`` when the measure passed, else ``FAILURE``.
        """
        config = self.harness()
        measure = self.measure(config, self.settings(config))
        self.console.header(self.COMMAND, f"project: {config.project.name}")
        self.show(measure)
        count = len(measure.findings)
        self.logger.info("Reported the budget with %d findings.", count)
        if measure.passed:
            self.console.text(self.DONE)
            return ExitCode.SUCCESS
        self.console.text(self.FAILED.format(count="1 finding" if count == 1 else f"{count} findings"))
        return ExitCode.FAILURE
