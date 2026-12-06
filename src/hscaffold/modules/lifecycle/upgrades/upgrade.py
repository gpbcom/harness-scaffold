from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.config.exceptions import SEHarnessFileError
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.enums import ExitCode
from hscaffold.managed.exceptions import SEGenerationFileUnwritable, SEManifestFileError
from hscaffold.managed.generations.generation import Generation
from hscaffold.managed.manifests.manifest_file import ManifestFile
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.exceptions import SEInvalidHarnessConfigException
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.lifecycle.changes.change import FileChange
from hscaffold.models.lifecycle.changes.enums import ChangeKind
from hscaffold.models.lifecycle.previews.preview import ChangePreview
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.manifests.manifest import Manifest
from hscaffold.modules.lifecycle.backups.backup_folder import BackupFolder
from hscaffold.modules.lifecycle.exceptions import SELifecycleConfigRefused, SELifecycleManifestUnreadable
from hscaffold.modules.lifecycle.previews.preview_screen import PreviewScreen
from hscaffold.modules.lifecycle.toolsets.toolset import Toolset
from hscaffold.modules.lifecycle.upgrades.upgrade_diff import UpgradeDiff
from hscaffold.modules.lifecycle.upgrades.upgrade_scope_render import ScopeRender
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.prompts.enums import ConfirmAnswer
from hscaffold.terminal.prompts.prompt_confirm import ConfirmPrompt
from hscaffold.terminal.themes.enums import LineKind


class Upgrade:
    """The flow behind ``hscaffold upgrade``: preview the changes, confirm, then write.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        YES_OPTION (ClassVar[str]): The option that confirms without a terminal.
        WRITE_QUESTION (ClassVar[str]): The question that asks to write the changes.
        REPLACE_QUESTION (ClassVar[str]): The question that asks to replace a file edited by hand.
        NO_TOOL (ClassVar[str]): The sentence printed when no AI tool is configured.
        UNATTENDED (ClassVar[str]): The sentence printed when nothing is written for lack of a terminal.
        DECLINED (ClassVar[str]): The sentence printed when the person declines.
        STAMP_FORMAT (ClassVar[str]): The format of the name of a backup folder, in UTC.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        scope (Optional[AiToolScope]): The only scope to upgrade, or ``None`` for every scope of the tools.
        dry_run (bool): Whether to show the changes and write nothing.
        assume_yes (bool): Whether to write without asking, skipping every file edited by hand.
        toolset (Toolset): The adapters of the configuration.
        console (TerminalConsole): The console everything is printed and asked through.
        logger (Logger): Logger instance.

    Notes:
        - **A file edited by hand is never overwritten unless the person confirms that file**, and a backup is saved.
        - **No file content is logged**, only paths and counts.
        - A second run on the same input changes nothing.
    """

    COMMAND: ClassVar[str] = "upgrade"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    YES_OPTION: ClassVar[str] = "--yes"
    WRITE_QUESTION: ClassVar[str] = "Write the changes?"
    REPLACE_QUESTION: ClassVar[str] = "Replace {path}? A backup is saved to .hscaffold/backups/."
    NO_TOOL: ClassVar[str] = "No AI tool is configured in harness.yaml: nothing to upgrade."
    UNATTENDED: ClassVar[str] = (
        "Nothing written: no terminal to confirm. Run hscaffold upgrade --yes to write the changes."
    )
    DECLINED: ClassVar[str] = "Nothing written."
    STAMP_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        scope: Optional[AiToolScope] = None,
        dry_run: bool = False,
        assume_yes: bool = False,
        toolset: Optional[Toolset] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the upgrade.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the running engine.
            scope (Optional[AiToolScope]): The only scope to upgrade, or ``None`` for every scope of the tools.
            dry_run (bool): Whether to show the changes and write nothing.
            assume_yes (bool): Whether to write without asking.
            toolset (Optional[Toolset]): The adapters, a new toolset when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version
        self.scope = scope
        self.dry_run = dry_run
        self.assume_yes = assume_yes
        self.toolset = toolset if toolset else Toolset()
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _load_config(self) -> HarnessConfig:
        """Load ``harness.yaml`` of the project.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SELifecycleConfigRefused: When the file is missing, unreadable, unparsable or invalid.
        """
        path = self.roots.project / self.CONFIG_FILE
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SELifecycleConfigRefused(f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action) from error
        self.logger.debug("Loaded %s.", path)
        return config

    def _read_manifest(self, root: Path) -> Optional[Manifest]:
        """Read the manifest of a scope.

        Args:
            root (Path): The root of the scope.

        Returns:
            Optional[Manifest]: The manifest, or ``None`` before the first generation.

        Raises:
            SELifecycleManifestUnreadable: When the manifest cannot be read or parsed.
        """
        try:
            return ManifestFile().read(root)
        except SEManifestFileError as error:
            self.logger.error("The manifest of %s cannot be read: %s.", root, type(error).__name__)
            raise SELifecycleManifestUnreadable(
                f"Cannot read the manifest of {root}: {error.cause}", "Run hscaffold doctor to diagnose it."
            ) from error

    def _replaceable(self, preview: ChangePreview, rendered: Set[str]) -> List[FileChange]:
        """List the drifted files the person may be asked to replace.

        Args:
            preview (ChangePreview): The preview of the scope.
            rendered (Set[str]): The paths the templates still render.

        Returns:
            List[FileChange]: The drifted changes edited by hand and still rendered.
        """
        found = [
            change
            for change in preview.drifted
            if change.reason == UpgradeDiff.EDITED_BY_HAND and change.path in rendered
        ]
        self.logger.debug("Found %d drifted files that can be replaced.", len(found))
        return found

    def _remove(self, root: Path, paths: Sequence[str]) -> int:
        """Delete files and the folders they leave empty, up to the scope root.

        Args:
            root (Path): The root of the scope, never removed.
            paths (Sequence[str]): The paths to remove, relative to the root.

        Returns:
            int: The number of files deleted.

        Raises:
            SEGenerationFileUnwritable: When a file or a folder cannot be removed.
        """
        removed = 0
        for path in paths:
            target = root / path
            if not target.is_file():
                continue
            try:
                target.unlink()
                removed += 1
                folder = target.parent
                while folder != root and root in folder.parents and not any(folder.iterdir()):
                    folder.rmdir()
                    folder = folder.parent
            except OSError as error:
                self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
                raise SEGenerationFileUnwritable(
                    f"Cannot remove {path}.", "Check that you may delete files in this folder."
                ) from error
            self.logger.debug("Removed %s.", path)
        return removed

    def _apply(
        self,
        root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        preview: ChangePreview,
        replaced: Sequence[str],
        manifest: Optional[Manifest],
    ) -> str:
        """Write the changes of one scope.

        Args:
            root (Path): The root of the scope.
            scope (AiToolScope): The scope.
            files (Sequence[Tuple[ManagedFile, bytes]]): Each rendered file with its content.
            preview (ChangePreview): The preview of the scope.
            replaced (Sequence[str]): The drifted paths the person chose to replace.
            manifest (Optional[Manifest]): The manifest read before.

        Returns:
            str: The sentence that says what was written.

        Raises:
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
        """
        kinds = {change.path: change.kind for change in preview.changes}
        removed_paths = [change.path for change in preview.changes if change.kind == ChangeKind.REMOVED]
        BackupFolder(root).save(replaced, datetime.now(UTC).strftime(self.STAMP_FORMAT))
        removed = self._remove(root, removed_paths)
        if removed_paths and manifest is not None:
            kept = [entry for entry in manifest.files if entry.path not in set(removed_paths)]
            ManifestFile().save(manifest.model_copy(update={"files": kept}), ManifestFile().location(root))
        batch = [
            (file, content)
            for file, content in files
            if kinds[file.path] in (ChangeKind.ADDED, ChangeKind.CHANGED, ChangeKind.UNCHANGED) or file.path in replaced
        ]
        Generation(root, scope, self.engine_version).generate(batch)
        written = len([file for file, _ in batch if kinds[file.path] != ChangeKind.UNCHANGED])
        skipped = len(preview.drifted) - len(replaced)
        self.logger.info("Wrote %d files, removed %d, skipped %d.", written, removed, skipped)
        return f"Written: {written} files. Removed: {removed}. Skipped: {skipped}. Manifest updated."

    def _upgrade_scope(self, config: HarnessConfig, scope: AiToolScope) -> ExitCode:
        """Preview, confirm and write one scope.

        Args:
            config (HarnessConfig): The validated configuration.
            scope (AiToolScope): The scope to upgrade.

        Returns:
            ExitCode: ``FAILURE`` when a drifted file was skipped or nothing was written for lack of a terminal.

        Raises:
            SELifecycleManifestUnreadable: When the manifest cannot be read.
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
        """
        root = self.roots.of(scope)
        manifest = self._read_manifest(root)
        files, overrides = ScopeRender(root, scope, self.toolset).render(config, self.scope)
        preview = UpgradeDiff(root).compare(scope, files, overrides, manifest, self.engine_version)
        PreviewScreen(self.console).display(preview, self.COMMAND)
        if preview.is_up_to_date or self.dry_run:
            self.logger.info("Wrote nothing for the %s scope.", scope.value)
            return ExitCode.SUCCESS
        replaced: List[str] = []
        if not self.assume_yes:
            for change in self._replaceable(preview, {file.path for file, _ in files}):
                question = self.REPLACE_QUESTION.format(path=change.path)
                if ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask() == ConfirmAnswer.YES:
                    replaced.append(change.path)
            answer = ConfirmPrompt(self.console, self.WRITE_QUESTION, self.YES_OPTION, default=False).ask()
        else:
            answer = ConfirmAnswer.YES
        match answer:
            case ConfirmAnswer.UNATTENDED:
                self.console.line(LineKind.WARNING, self.UNATTENDED)
                return ExitCode.FAILURE
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, self.DECLINED)
                return ExitCode.SUCCESS
            case ConfirmAnswer.YES:
                self.console.line(LineKind.DONE, self._apply(root, scope, files, preview, replaced, manifest))
        return ExitCode.FAILURE if len(preview.drifted) > len(replaced) else ExitCode.SUCCESS

    ############################
    # Publicly Exposed Methods #
    ############################

    def upgrade(self) -> ExitCode:
        """Upgrade the managed files of every scope of the configured tools.

        Returns:
            ExitCode: The highest code of the scopes, ``SUCCESS`` when there is nothing to upgrade.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SELifecycleManifestUnreadable: When a manifest cannot be read.
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
        """
        config = self._load_config()
        scopes = self.toolset.scopes(config, self.scope)
        if not scopes:
            self.console.line(LineKind.INFORMATION, self.NO_TOOL)
            self.logger.info("No AI tool is configured.")
            return ExitCode.SUCCESS
        codes = [self._upgrade_scope(config, scope) for scope in scopes]
        self.logger.info("Upgraded %d scopes.", len(codes))
        return ExitCode(max(codes))
