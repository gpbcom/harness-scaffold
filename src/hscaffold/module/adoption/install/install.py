from __future__ import annotations

# Standard library imports
import os
from collections import Counter
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import Callable, ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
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
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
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
from hscaffold.module.adoption.install.retire.retire import RuleFileRetirement
from hscaffold.module.adoption.install.rule.rule import AdoptedRuleFiles
from hscaffold.module.adoption.install.team.team import OwnedFileSearch
from hscaffold.module.adoption.install.view.view import InstallView
from hscaffold.module.adoption.install.write.write import InstallWrite
from hscaffold.module.adoption.review.exception import SEReviewFileError
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.own.clash.clash import NameClashResolver
from hscaffold.module.lifecycle.own.entry.entry import OwnedEntry
from hscaffold.module.lifecycle.own.exception import SEOwnClashUnmovable
from hscaffold.module.lifecycle.own.folder.folder import ToolFolderSet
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
        CLASH_REASON (ClassVar[str]): The reason of a name clash, with ``{renamed_to}`` for the new path.
        RETIRE_LINE (ClassVar[str]): The line of a rule file that can be removed, ``{path}`` being the file.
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
        - **The bytes of a team file change only by the person's choice**: a rename, an override or a replace
          (BR-F2-07).
    """

    COMMAND: ClassVar[str] = "adopt"
    QUESTION: ClassVar[str] = "Install the harness and replace these files?"
    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    NEW_REASON: ClassVar[str] = "new"
    REPLACED_REASON: ClassVar[str] = "replaced, backup in {backup}"
    RULE_TOOL: ClassVar[str] = "hscaffold"
    CLASH_REASON: ClassVar[str] = "name clash: rename to {renamed_to}, keep as an override, or replace"
    RETIRE_LINE: ClassVar[str] = "{path}: every rule of it is now a harness rule, so you may remove it."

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
        return ReportCount(
            by_status=[CountEntry(key=key, count=count) for key, count in by_status.items()],
            by_origin=[CountEntry(key=key, count=count) for key, count in by_origin.items()],
        )

    def _finish(
        self,
        started: datetime,
        outcome: ReportOutcome,
        backups: Sequence[ReportBackup],
        installed: Sequence[str],
        doctor: Optional[ReportDoctor] = None,
        failure: Optional[str] = None,
        clashes: Sequence[NameClash] = (),
        team_owned: Sequence[str] = (),
    ) -> None:
        """Build the adoption report, write it and show it.

        Args:
            started (datetime): When the run started.
            outcome (ReportOutcome): How the run ended.
            backups (Sequence[ReportBackup]): The replaced files and their copies.
            installed (Sequence[str]): The installed files.
            doctor (Optional[ReportDoctor]): The outcome of the doctor, ``None`` when it did not run.
            failure (Optional[str]): The message of a failed run.
            clashes (Sequence[NameClash]): The name clashes with the choice made for each.
            team_owned (Sequence[str]): The files listed team-owned.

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
            clashes=list(clashes),
            team_owned=sorted(team_owned),
        )
        AdoptionReportFile(self.state.root).write(self.report)
        InstallView(self.console).display(self.report)
        self.logger.info("Finished the installation with the outcome %s.", outcome.value)

    def _find_clashes(
        self,
        config: HarnessConfig,
        files: Sequence[Tuple[ManagedFile, bytes]],
        manifest: Optional[Manifest],
        folders: Sequence[str],
    ) -> List[NameClash]:
        """Find the name clashes, the key-managed settings files left out (BR-F2-07).

        Args:
            config (HarnessConfig): The configuration of the adopted project.
            files (Sequence[Tuple[ManagedFile, bytes]]): The rendered files and their content.
            manifest (Optional[Manifest]): The manifest of the project, if any.
            folders (Sequence[str]): The folders of the chosen tools.

        Returns:
            List[NameClash]: The clashes, sorted by path.

        Raises:
            SEOwnClashUnmovable: If a file of the team cannot be read.
        """
        merged: Set[str] = set()
        for adapter in AdapterLookup(self.registry).ai_tools(config, AiToolScope.PROJECT, None):
            try:
                merged.update(adapter.key_managed_paths(AiToolScope.PROJECT))
            except SEAdapterScopeUnsupported:
                self.logger.debug("%s declares no key-managed paths.", adapter.ID)
        whole = [item for item in files if item[0].path not in merged]
        self.logger.debug("Looking for clashes among %d files.", len(whole))
        return NameClashResolver(self.state.root, self.console).find(whole, manifest, folders)

    def _previewed(self, preview: ChangePreview, clashes: Sequence[NameClash], team: Sequence[str]) -> ChangePreview:
        """Show each clash and each team file as kept in the preview.

        Args:
            preview (ChangePreview): The comparison of the files to write with the disk.
            clashes (Sequence[NameClash]): The name clashes.
            team (Sequence[str]): The team's files.

        Returns:
            ChangePreview: The preview, the change of a clashing file replaced by a kept one.
        """
        clashing = {clash.path for clash in clashes}
        kept = [
            FileChange(
                path=clash.path, kind=ChangeKind.KEPT, reason=self.CLASH_REASON.format(renamed_to=clash.renamed_to)
            )
            for clash in clashes
        ]
        kept += OwnedFileSearch(self.state.root).changes(team)
        changes = [change for change in preview.changes if change.path not in clashing]
        self.logger.debug("Added %d kept files to the preview.", len(kept))
        return preview.model_copy(update={"changes": sorted([*changes, *kept], key=lambda change: change.path)})

    def _unlisted(self, team: Sequence[str], manifest: Optional[Manifest]) -> List[str]:
        """List the team files the manifest does not yet list as team-owned.

        Args:
            team (Sequence[str]): The team's files.
            manifest (Optional[Manifest]): The manifest of the project, if any.

        Returns:
            List[str]: The files still to list, in the order given.
        """
        entries = {path: manifest.entry(path) if manifest else None for path in team}
        found = [path for path, entry in entries.items() if entry is None or not entry.is_team_owned]
        self.logger.debug("%d team files are not listed yet.", len(found))
        return found

    def _retire(self, paths: Sequence[str]) -> None:
        """Delete the rule files the person chose to remove, their backup already made.

        Args:
            paths (Sequence[str]): The files, relative to the project root.

        Raises:
            SEInstallWriteError: If a file cannot be removed.
        """
        for path in paths:
            try:
                (self.state.root / path).unlink()
            except OSError as error:
                self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
                raise SEInstallWriteError(
                    f"Cannot remove {path}: {type(error).__name__}.",
                    "Check that you may remove the file, then run the command again.",
                ) from error
        self.logger.info("Removed %d rule files.", len(paths))

    def _team_entries(self, paths: Sequence[str], folders: Sequence[str]) -> List[ManifestEntry]:
        """Build the team-owned entries of the files still there, after the safety scan (REQ-T08-06).

        Args:
            paths (Sequence[str]): The team's files, those moved or removed included.
            folders (Sequence[str]): The folders of the chosen tools.

        Returns:
            List[ManifestEntry]: One entry per file that exists and that the person did not leave out.

        Raises:
            SEInstallWriteError: If a file cannot be read.
        """
        builder = OwnedEntry()
        entries: List[ManifestEntry] = []
        batch: List[Tuple[ManagedFile, bytes]] = []
        for path in sorted(set(paths)):
            if not (self.state.root / path).is_file():
                self.logger.debug("%s was moved or removed.", path)
                continue
            try:
                content = (self.state.root / path).read_bytes()
            except OSError as error:
                self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
                raise SEInstallWriteError(
                    f"Cannot read {path}: {type(error).__name__}.",
                    "Check that you may read the file, then run the command again.",
                ) from error
            entry = builder.build(path, content, folders)
            entries.append(entry)
            managed = ManagedFile(path=path, tool=entry.tool, kind=entry.kind, template=entry.template)
            batch.append((managed, content))
        reviewed = {managed.path for managed, _ in SafetyScan(self.console).review(batch)}
        self.logger.info("Listing %d of %d team files.", len(reviewed), len(entries))
        return [entry for entry in entries if entry.path in reviewed]

    def _undo_renames(self, clashes: Sequence[NameClash]) -> None:
        """Put the renamed files of the team back at their own paths after a failed installation (UC-F2-07).

        Args:
            clashes (Sequence[NameClash]): The clashes with their choice.

        Notes:
            - A renamed place was free before the run, so whatever it holds was moved there by the run.
            - A copy is removed when its original is already restored with the same bytes, and kept when they differ.
        """
        for clash in clashes:
            if clash.choice is not ClashChoice.RENAME:
                continue
            old, new = PurePosixPath(clash.path).parts, PurePosixPath(clash.renamed_to).parts
            depth = next(index for index, (one, other) in enumerate(zip(old, new, strict=True)) if one != other) + 1
            source = self.state.root.joinpath(*new[:depth])
            target = self.state.root.joinpath(*old[:depth])
            moved = [source] if source.is_file() else [item for item in source.rglob("*") if item.is_file()]
            try:
                for item in moved:
                    original = target / item.relative_to(source)
                    if not original.exists():
                        original.parent.mkdir(parents=True, exist_ok=True)
                        item.rename(original)
                    elif original.read_bytes() == item.read_bytes():
                        item.unlink()
                folders = [source, *source.rglob("*")] if source.is_dir() else []
                for folder in sorted(folders, key=lambda entry: len(entry.parts), reverse=True):
                    if folder.is_dir() and not any(folder.iterdir()):
                        folder.rmdir()
            except OSError as error:
                self.logger.warning("Cannot put %s back: %s.", clash.path, type(error).__name__)
        self.logger.debug("Undid the renames of the run.")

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
        rendered_rules = AdoptedRuleFiles(self.state.root).render(config, self.state.rules)
        texts = {entry.key: entry.value for entry in rendered_rules.texts}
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
            SEOwnClashUnmovable: If a clashing file cannot be read.
            SEInstallReportError: If the report holds a secret or cannot be written.
        """
        self._refuse_agent()
        started = self.clock()
        builder = AdoptedConfig(self.registry)
        config = builder.build(self.state)
        config_text = builder.text(config)
        files = self.render(config)
        backup = InstallBackup(self.state.root, self.run_id(started))
        tool_folders = ToolFolderSet(AdapterLookup(self.registry))
        folders = tool_folders.folders(config, AiToolScope.PROJECT)
        exceptions = tool_folders.exceptions(config, AiToolScope.PROJECT)
        manifest = ManifestFile().read(self.state.root)
        clashes = self._find_clashes(config, files, manifest, folders)
        generated = [*[managed.path for managed, _ in files], InstallWrite.CONFIG_FILE]
        search = OwnedFileSearch(self.state.root)
        team = search.find(folders, exceptions, generated, [clash.path for clash in clashes])
        self.changes = self._previewed(self.preview(files, config_text, backup), clashes, team)
        unlisted = self._unlisted(team, manifest)
        if self.changes.is_up_to_date and not clashes and not unlisted:
            InstallView(self.console).show_unchanged()
            self.logger.info("Nothing to change.")
            return ExitCode.SUCCESS
        UpgradePreview(self.COMMAND, self.console).display(self.changes)
        retirement = RuleFileRetirement(self.console)
        candidates = retirement.candidates(unlisted, self.state.rules)
        for path in candidates:
            self.console.text(self.RETIRE_LINE.format(path=path))
        if self.options.dry_run:
            self.logger.info("Dry run: nothing written.")
            return ExitCode.SUCCESS
        resolver = NameClashResolver(self.state.root, self.console)
        chosen = resolver.ask(clashes, self.options.assume_yes)
        if chosen is None:
            self.logger.warning("Nothing written: the name clashes have no answer.")
            return ExitCode.FAILURE
        approval = WriteApproval(self.console, self.options.assume_yes)
        stop = approval.settle(approval.confirm(self.QUESTION), self.COMMAND)
        if stop is not None:
            self.logger.info("The installation was not confirmed.")
            return stop
        backups: List[ReportBackup] = []
        try:
            replaced = [change.path for change in self.changes.pending if change.kind is ChangeKind.CHANGED]
            replaced += [clash.path for clash in chosen]
            backups = backup.copy(replaced)
            removed = retirement.ask(candidates, self.options.assume_yes)
            backups += backup.copy(removed)
            self._retire(removed)
            renamed = resolver.move(chosen)
            batch = resolver.batch(files, chosen)
            owned = self._team_entries([*team, *renamed], folders)
            written = InstallWrite(self.state.root, self.engine_version, backup).write(
                batch, config_text, backups, owned=owned
            )
        except (SEInstallBackupError, SEInstallWriteError, SEOwnClashUnmovable) as error:
            self.logger.warning("The installation failed with %s.", type(error).__name__)
            backup.restore(backups)
            self._undo_renames(chosen)
            self._finish(started, ReportOutcome.FAILED, backups, [], failure=str(error), clashes=chosen)
            return error.EXIT_CODE
        doctor = await self._diagnose()
        outcome = ReportOutcome.INSTALLED if doctor.passed else ReportOutcome.PARTIAL
        installed = [entry.path for entry in written.files if not entry.is_team_owned]
        team_owned = [entry.path for entry in owned]
        self._finish(started, outcome, backups, installed, doctor=doctor, clashes=chosen, team_owned=team_owned)
        return ExitCode.SUCCESS if doctor.passed else ExitCode.FAILURE
