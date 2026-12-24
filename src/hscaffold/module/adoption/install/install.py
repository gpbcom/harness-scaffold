from __future__ import annotations

# Standard library imports
import os
from collections import Counter
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.model.module.adoption.report.count.count import ReportCount
from hscaffold.model.module.adoption.report.doctor.doctor import ReportDoctor
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.report.report import AdoptionReport
from hscaffold.model.module.adoption.report.scan.scan import ReportScan
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.adoption.install.backup.backup import InstallBackup
from hscaffold.module.adoption.install.config.config import AdoptedConfig
from hscaffold.module.adoption.install.exception import (
    SEInstallAgentConfirmationError,
    SEInstallBackupError,
    SEInstallError,
    SEInstallWriteError,
)
from hscaffold.module.adoption.install.report.report import AdoptionReportFile
from hscaffold.module.adoption.install.rule.rule import AdoptedRuleFiles
from hscaffold.module.adoption.install.view.view import InstallView
from hscaffold.module.adoption.install.write.write import InstallWrite
from hscaffold.module.adoption.review.exception import SEReviewFileError
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.rule.draft.stage.stage import RuleDraftStage
from hscaffold.module.rule.render.render import RuleRender


class AdoptionInstall:
    """The installation of the harness on an adopted project (UC-F2-07, FL-F2-01 step 8).

    Attributes:
        COMMAND (ClassVar[str]): The command named on the screen.
        QUESTION (ClassVar[str]): The question asked before the write.
        AGENT_VARIABLE (ClassVar[str]): The variable that is set, and not empty, in a process started for an agent.
        NEW_REASON (ClassVar[str]): The reason of a file that does not exist yet.
        REPLACED_REASON (ClassVar[str]): The reason of a file that is replaced, with ``{backup}`` for its copy.
        RULE_TOOL (ClassVar[str]): The tool the manifest names for the adopted rule files.
        state (AdoptState): The state of the adoption.
        console (TerminalConsole): The console everything is printed through.
        registry (Registry): The registry of packs and adapters.
        options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
        engine_version (str): The version of the engine.
        home (Path): The global scope root.
        doctor (Doctor): The doctor run after the writes.
        clock (Callable[[], datetime]): Gives the current UTC time.
        report (Optional[AdoptionReport]): The report written, ``None`` until then.
        changes (Optional[ChangePreview]): The preview of the run, ``None`` until it is built.
        logger (Logger): The logger of the class.

    Notes:
        - It is no ``Runnable``: ``InstallStep`` runs it.
        - **No content of a file is logged**, only paths and counts.
    """

    COMMAND: ClassVar[str] = "adopt"
    QUESTION: ClassVar[str] = "Install the harness and replace these files?"
    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    NEW_REASON: ClassVar[str] = "new"
    REPLACED_REASON: ClassVar[str] = "replaced, backup in {backup}"
    RULE_TOOL: ClassVar[str] = "hscaffold"

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        options: AdoptOptions,
        engine_version: str,
        home: Optional[Path] = None,
        doctor: Optional[Doctor] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the installation.

        Args:
            state (AdoptState): The state of the adoption.
            console (TerminalConsole): The console everything is printed through.
            registry (Registry): The registry of packs and adapters.
            options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
            engine_version (str): The version of the engine.
            home (Optional[Path]): The global scope root, the user's home when ``None``.
            doctor (Optional[Doctor]): The doctor run after the writes, one of the project scope when ``None``.
            clock (Optional[Callable[[], datetime]]): Gives the current UTC time.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.state = state
        self.console = console
        self.registry = registry
        self.options = options
        self.engine_version = engine_version
        self.home = home if home else Path.home()
        self.doctor = (
            doctor
            if doctor
            else Doctor(
                ScopeRoots(project=state.root, home=self.home),
                engine_version,
                scope=AiToolScope.PROJECT,
                git_host=False,
            )
        )
        self.clock: Callable[[], datetime] = clock if clock else self._now
        self.report: Optional[AdoptionReport] = None
        self.changes: Optional[ChangePreview] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _now(self) -> datetime:
        """Give the current time, the default ``clock``.

        Returns:
            datetime: The time in UTC.
        """
        return datetime.now(UTC)

    def _refuse_agent(self) -> None:
        """Refuse a ``--yes`` given in a process started for an agent (REQ-T08-04).

        Raises:
            SEInstallAgentConfirmationError: If ``--yes`` was given and ``AGENT_VARIABLE`` is set.
        """
        if self.options.assume_yes and os.environ.get(self.AGENT_VARIABLE):
            self.logger.error("An agent gave --yes to the installation.")
            raise SEInstallAgentConfirmationError(
                "An agent cannot confirm the installation with --yes.",
                "Ask a person to run the command and to answer the question.",
            )
        self.logger.debug("The confirmation is open to the caller.")

    def _change(self, path: str, content: bytes, backup: InstallBackup) -> FileChange:
        """Compare one file to write with the disk.

        Args:
            path (str): The file, relative to the project root.
            content (bytes): The content to write.
            backup (InstallBackup): The backups of the run.

        Returns:
            FileChange: ``ADDED`` when absent, ``CHANGED`` when its bytes differ, else ``UNCHANGED``.

        Raises:
            SEInstallError: If the file cannot be read.
        """
        disk = self.state.root / path
        try:
            current = disk.read_bytes() if disk.is_file() else None
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEInstallError(
                f"Cannot read {path}: {type(error).__name__}, so nothing was written.",
                "Check that you may read the file, then run the command again.",
            ) from error
        self.logger.debug("Compared %s with the disk.", path)
        if current is None:
            return FileChange(path=path, kind=ChangeKind.ADDED, reason=self.NEW_REASON)
        if current != content:
            reason = self.REPLACED_REASON.format(backup=backup.path_of(path))
            return FileChange(path=path, kind=ChangeKind.CHANGED, reason=reason)
        return FileChange(path=path, kind=ChangeKind.UNCHANGED)

    def _scan(self) -> ReportScan:
        """Summarise the scan of the project for the report.

        Returns:
            ReportScan: The names and paths the scan found, empty with no scan.
        """
        scan = self.state.scan
        if scan is None:
            self.logger.warning("The report holds no scan of the project.")
            return ReportScan()
        managers = [language.package_manager for language in scan.languages if language.package_manager]
        self.logger.debug("Summarised the scan of %d languages.", len(scan.languages))
        return ReportScan(
            languages=[language.id for language in scan.languages],
            package_managers=list(dict.fromkeys(managers)),
            git_host=scan.host.adapter_id if scan.host else None,
            ci_files=[found.path for found in scan.ci_files],
            ai_tools=[tool.id for tool in scan.ai_tools],
            specifications=scan.specifications,
            front_ends=scan.front_ends,
        )

    def _rejected(self) -> int:
        """Count the rules the person rejected, which the state no longer holds.

        Returns:
            int: The rejected decisions of the review file whose rule is not counted already.
        """
        review = ReviewFile(self.state.root)
        if not review.exists():
            self.logger.debug("There is no review file.")
            return 0
        try:
            decisions = review.read()
        except SEReviewFileError as error:
            self.logger.warning("The rejected rules are not counted: %s.", type(error).__name__)
            return 0
        counted = {rule.id for rule in self.state.rules if rule.status is ExtractedRuleStatus.REJECTED}
        rejected = [item for item in decisions if item.status is DecisionStatus.REJECTED and item.id not in counted]
        self.logger.debug("Counted %d rejected decisions.", len(rejected))
        return len(rejected)

    def _counts(self) -> ReportCount:
        """Count the rules by status and by origin.

        Returns:
            ReportCount: The counts, the rejected decisions of the review included in the statuses.
        """
        by_status: Counter[str] = Counter(rule.status.value for rule in self.state.rules)
        rejected = self._rejected()
        if rejected:
            by_status[ExtractedRuleStatus.REJECTED.value] += rejected
        by_origin = Counter(rule.origin.value for rule in self.state.rules)
        self.logger.debug("Counted the rules of %d origins.", len(by_origin))
        return ReportCount(by_status=dict(by_status), by_origin=dict(by_origin))

    def _finish(
        self,
        started: datetime,
        outcome: ReportOutcome,
        backups: Sequence[ReportBackup],
        installed: Sequence[str],
        doctor: Optional[ReportDoctor] = None,
        failure: Optional[str] = None,
    ) -> None:
        """Build the adoption report, write it and show it.

        Args:
            started (datetime): When the run started.
            outcome (ReportOutcome): How the run ended.
            backups (Sequence[ReportBackup]): The replaced files and their copies.
            installed (Sequence[str]): The installed files.
            doctor (Optional[ReportDoctor]): The outcome of the doctor, ``None`` when it did not run.
            failure (Optional[str]): The message of a failed run.

        Raises:
            SEInstallReportError: If the report holds a secret or cannot be written.
        """
        found = self.state.scan.gaps if self.state.scan else []
        gaps = [*self.state.not_read, *[gap for gap in found if gap not in self.state.not_read]]
        kept = [rule for rule in self.state.rules if rule.status in AdoptedRuleFiles.KEPT]
        self.report = AdoptionReport(
            run_id=self.run_id(started),
            started_at=started,
            finished_at=self.clock(),
            project_root=self.state.root.resolve().as_posix(),
            tool_version=self.engine_version,
            outcome=outcome,
            scan=self._scan(),
            rules=self.state.rules,
            counts=self._counts(),
            unenforced=[rule.id for rule in kept if not rule.enforced],
            not_read=gaps,
            backups=list(backups),
            installed=list(installed),
            doctor=doctor,
            failure=failure,
        )
        AdoptionReportFile(self.state.root).write(self.report)
        InstallView(self.console).display(self.report)
        self.logger.info("Finished the installation with the outcome %s.", outcome.value)

    async def _diagnose(self) -> ReportDoctor:
        """Run the doctor and summarise it.

        Returns:
            ReportDoctor: Whether it passed, its counts and one line per failing check.
        """
        diagnostic = await self.doctor.diagnose()
        failing = [
            f"{check.subject}: {check.fix or check.detail}"
            for check in diagnostic.checks
            if check.status is CheckStatus.FAIL
        ]
        self.logger.info("The doctor found %d problems.", diagnostic.problems)
        return ReportDoctor(
            passed=diagnostic.exit_code == ExitCode.SUCCESS,
            problems=diagnostic.problems,
            warnings=diagnostic.warnings,
            failing=failing,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def run_id(self, moment: datetime) -> str:
        """Give the identifier of a run.

        Args:
            moment (datetime): When the run started.

        Returns:
            str: The time in UTC, as ``%Y-%m-%dT%H-%M-%SZ``.
        """
        return moment.astimezone(UTC).strftime("%Y-%m-%dT%H-%M-%SZ")

    def render(self, config: HarnessConfig) -> List[Tuple[ManagedFile, bytes]]:
        """Render every file of the installation, writing nothing in the project.

        Args:
            config (HarnessConfig): The configuration of the adopted project.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The rule files and the managed files of the project scope, sorted by
                path.

        Raises:
            SERuleDraftStageError: If the draft stage cannot be built.
        """
        texts = AdoptedRuleFiles(self.state.root).render(config, self.state.rules).texts
        files = {
            path: (
                ManagedFile(path=path, tool=self.RULE_TOOL, kind=ManagedFileKind.RULE, template=RuleRender.TEMPLATE_ID),
                text.encode("utf-8"),
            )
            for path, text in texts.items()
        }
        stage = RuleDraftStage(self.state.root)
        try:
            rendered, _ = ScopeRender(stage.build(texts), AiToolScope.PROJECT).render(config)
        finally:
            stage.discard()
        files.update({managed.path: (managed, content) for managed, content in rendered})
        self.logger.info("Rendered %d files for the installation.", len(files))
        return [files[path] for path in sorted(files)]

    def preview(
        self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backup: InstallBackup
    ) -> ChangePreview:
        """Compare every file to write, ``harness.yaml`` included, with the disk, reading only.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The managed files and their content.
            config_text (str): The text of ``harness.yaml``.
            backup (InstallBackup): The backups of the run.

        Returns:
            ChangePreview: One change per file, sorted by path.

        Raises:
            SEInstallError: If a file cannot be read.
        """
        contents = {managed.path: content for managed, content in files}
        contents[InstallWrite.CONFIG_FILE] = config_text.encode("utf-8")
        self.logger.debug("Comparing %d files.", len(contents))
        return ChangePreview(
            scope=AiToolScope.PROJECT,
            manifest=f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}",
            engine_to=self.engine_version,
            changes=[self._change(path, contents[path], backup) for path in sorted(contents)],
            overrides_kept=sum(1 for managed, _ in files if managed.override),
        )

    async def install(self) -> ExitCode:
        """Preview, confirm, back up, write, check and report the installation.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when nothing could be confirmed, the write failed or the doctor
                did.

        Raises:
            SEInstallAgentConfirmationError: If an agent gives ``--yes``.
            SEInstallError: If a file to replace cannot be read or the state holds no scan.
            SEInstallReportError: If the report holds a secret or cannot be written.
        """
        self._refuse_agent()
        started = self.clock()
        builder = AdoptedConfig(self.registry)
        config = builder.build(self.state)
        config_text = builder.text(config)
        files = self.render(config)
        backup = InstallBackup(self.state.root, self.run_id(started))
        self.changes = self.preview(files, config_text, backup)
        if self.changes.is_up_to_date:
            InstallView(self.console).show_unchanged()
            self.logger.info("Nothing to change.")
            return ExitCode.SUCCESS
        UpgradePreview(self.COMMAND, self.console).display(self.changes)
        if self.options.dry_run:
            self.logger.info("Dry run: nothing written.")
            return ExitCode.SUCCESS
        approval = WriteApproval(self.console, self.options.assume_yes)
        stop = approval.settle(approval.confirm(self.QUESTION), self.COMMAND)
        if stop is not None:
            self.logger.info("The installation was not confirmed.")
            return stop
        backups: List[ReportBackup] = []
        try:
            backups = backup.copy([change.path for change in self.changes.pending if change.kind is ChangeKind.CHANGED])
            manifest = InstallWrite(self.state.root, self.engine_version, backup).write(files, config_text, backups)
        except (SEInstallBackupError, SEInstallWriteError) as error:
            self.logger.warning("The installation failed with %s.", type(error).__name__)
            self._finish(started, ReportOutcome.FAILED, backups, [], failure=str(error))
            return error.EXIT_CODE
        doctor = await self._diagnose()
        outcome = ReportOutcome.INSTALLED if doctor.passed else ReportOutcome.PARTIAL
        installed = [entry.path for entry in manifest.files]
        self._finish(started, outcome, backups, installed, doctor=doctor)
        return ExitCode.SUCCESS if doctor.passed else ExitCode.FAILURE
