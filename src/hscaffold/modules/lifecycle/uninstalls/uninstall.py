from __future__ import annotations

# Standard library imports
import os
import shutil
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.managed.drift.drift_check import DriftCheck
from hscaffold.managed.exceptions import SEManifestFileError
from hscaffold.managed.manifests.manifest_file import ManifestFile
from hscaffold.managed.overrides.override_folder import OverrideFolder
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.lifecycle.changes.change import FileChange
from hscaffold.models.lifecycle.changes.enums import ChangeKind
from hscaffold.models.lifecycle.previews.preview import ChangePreview
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.models.managed.drift.findings.enums import DriftState
from hscaffold.models.managed.manifests.manifest import Manifest
from hscaffold.modules.lifecycle.backups.backup_folder import BackupFolder
from hscaffold.modules.lifecycle.exceptions import (
    SELifecycleManifestUnreadable,
    SELifecyclePathOutsideScope,
    SELifecycleScopeMissing,
)
from hscaffold.modules.lifecycle.previews.preview_screen import PreviewScreen
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.prompts.enums import ConfirmAnswer
from hscaffold.terminal.prompts.prompt_confirm import ConfirmPrompt
from hscaffold.terminal.themes.enums import LineKind


class Uninstall:
    """Remove the files of one scope's manifest, then the folders they leave empty, then the manifest.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        YES_OPTION (ClassVar[str]): The option that answers the questions without a terminal.
        REMOVE_QUESTION (ClassVar[str]): The question asked once, before anything is removed.
        REMOVE_EDITED_QUESTION (ClassVar[str]): The question asked for each file edited by hand.
        MANAGED (ClassVar[str]): The reason of an untouched managed file.
        EDITED_BY_HAND (ClassVar[str]): The reason of a managed file edited by hand.
        BACKUP_STAMP_FORMAT (ClassVar[str]): The UTC format of the name of a backup folder.
        roots (ScopeRoots): The root folder of each scope.
        scope (Optional[AiToolScope]): The scope to uninstall, ``None`` when the person gave none.
        dry_run (bool): Whether to list the files and remove nothing.
        assume_yes (bool): Whether the removal is confirmed without a question.
        purge_overrides (bool): Whether the overrides folder is removed too.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **Only the files of the manifest are removed**, never ``harness.yaml``, the other scope or any other file.
        - **A manifest entry is checked before anything is removed**: a path that leaves the root is refused.
        - **A file edited by hand is kept unless the person confirms it, and it is backed up first.**
        - Nothing is logged of a file but its path.
    """

    COMMAND: ClassVar[str] = "uninstall"
    YES_OPTION: ClassVar[str] = "--yes"
    REMOVE_QUESTION: ClassVar[str] = "Remove these files?"
    REMOVE_EDITED_QUESTION: ClassVar[str] = (
        "Remove {path}? It was edited by hand. A backup is saved to .hscaffold/backups/."
    )
    MANAGED: ClassVar[str] = "managed file"
    EDITED_BY_HAND: ClassVar[str] = "edited by hand"
    BACKUP_STAMP_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"

    def __init__(
        self,
        roots: ScopeRoots,
        scope: Optional[AiToolScope] = None,
        dry_run: bool = False,
        assume_yes: bool = False,
        purge_overrides: bool = False,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            scope (Optional[AiToolScope]): The scope to uninstall, ``None`` when none was given.
            dry_run (bool): Whether to remove nothing.
            assume_yes (bool): Whether to remove without asking.
            purge_overrides (bool): Whether to remove the overrides folder too.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.roots = roots
        self.scope = scope
        self.dry_run = dry_run
        self.assume_yes = assume_yes
        self.purge_overrides = purge_overrides
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _installed_scopes(self) -> str:
        """Build the cause of a missing scope, naming the scopes that are installed.

        Returns:
            str: The sentence that lists the installed scopes.
        """
        installed = [scope.value for scope in (AiToolScope.PROJECT, AiToolScope.GLOBAL) if self._has_manifest(scope)]
        cause = f"Installed scopes: {', '.join(installed)}." if installed else "No scope is installed."
        self.logger.debug("Found %d installed scopes.", len(installed))
        return cause

    def _has_manifest(self, scope: AiToolScope) -> bool:
        """Tell whether a scope has a manifest.

        Args:
            scope (AiToolScope): The scope.

        Returns:
            bool: True when its manifest file exists.
        """
        return ManifestFile().location(self.roots.of(scope)).exists()

    def _read(self, root: Path) -> Optional[Manifest]:
        """Read the manifest of the scope.

        Args:
            root (Path): The root of the scope.

        Returns:
            Optional[Manifest]: The manifest, or ``None`` when there is none.

        Raises:
            SELifecycleManifestUnreadable: If the manifest cannot be read or is invalid.
        """
        try:
            return ManifestFile().read(root)
        except SEManifestFileError as error:
            self.logger.error("The manifest of %s cannot be read: %s.", root, type(error).__name__)
            raise SELifecycleManifestUnreadable(
                error.cause, "Run hscaffold doctor to diagnose the manifest."
            ) from error

    def _check_inside(self, root: Path, manifest: Manifest) -> None:
        """Refuse a manifest entry whose resolved path leaves the scope root.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Raises:
            SELifecyclePathOutsideScope: If an entry resolves outside the root.
        """
        real_root = Path(os.path.realpath(root))
        for entry in manifest.files:
            real = Path(os.path.realpath(root / entry.path))
            if not real.is_relative_to(real_root):
                self.logger.error("The manifest entry %s leaves the scope root.", entry.path)
                raise SELifecyclePathOutsideScope(
                    f"The manifest entry {entry.path} resolves outside the scope root.",
                    "Fix or remove the entry in the manifest, then run the command again.",
                )
        self.logger.debug("Checked %d manifest entries against the root.", len(manifest.files))

    def _preview(self, root: Path, manifest: Manifest) -> Tuple[ChangePreview, List[str], List[str], List[str]]:
        """Build the preview of the removal and sort the files.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            Tuple[ChangePreview, List[str], List[str], List[str]]: The preview, the paths to remove, the drifted
                paths and the paths already missing.
        """
        report = DriftCheck(root, {entry.path: entry.hash for entry in manifest.files}).check()
        problems = {
            finding.path for finding in report.findings if finding.state in (DriftState.DRIFTED, DriftState.UNREADABLE)
        }
        missing = {finding.path for finding in report.findings if finding.state == DriftState.MISSING}
        removable = sorted(entry.path for entry in manifest.files if entry.path not in problems | missing)
        drifted = sorted(problems)
        changes = [FileChange(path=path, kind=ChangeKind.REMOVED, reason=self.MANAGED) for path in removable]
        changes += [FileChange(path=path, kind=ChangeKind.DRIFTED, reason=self.EDITED_BY_HAND) for path in drifted]
        preview = ChangePreview(
            scope=manifest.scope,
            manifest=f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}",
            changes=changes,
        )
        self.logger.debug("Planned %d removals and %d kept files.", len(removable), len(drifted))
        return preview, removable, drifted, sorted(missing)

    def _confirmed_drifted(self, drifted: List[str]) -> List[str]:
        """Ask about each file edited by hand.

        Args:
            drifted (List[str]): The paths edited by hand.

        Returns:
            List[str]: The paths the person agreed to remove.
        """
        confirmed: List[str] = []
        if self.assume_yes:
            return confirmed
        for path in drifted:
            question = self.REMOVE_EDITED_QUESTION.format(path=path)
            answer = ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask()
            match answer:
                case ConfirmAnswer.YES:
                    confirmed.append(path)
                case ConfirmAnswer.NO | ConfirmAnswer.UNATTENDED:
                    self.logger.debug("Keeping %s.", path)
        return confirmed

    def _approved(self, removable: List[str], confirmed: List[str]) -> Optional[ExitCode]:
        """Ask once whether to remove, unless ``--yes`` answered.

        Args:
            removable (List[str]): The untouched managed files.
            confirmed (List[str]): The edited files the person agreed to remove.

        Returns:
            Optional[ExitCode]: ``None`` to go on, or the exit code that ends the flow.
        """
        if self.assume_yes or not (removable or confirmed):
            return None
        answer = ConfirmPrompt(self.console, self.REMOVE_QUESTION, self.YES_OPTION, default=False).ask()
        match answer:
            case ConfirmAnswer.YES:
                return None
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, "Nothing removed.")
                self.logger.info("The person declined the removal.")
                return ExitCode.SUCCESS
            case ConfirmAnswer.UNATTENDED:
                self.console.line(
                    LineKind.REFUSED, f"Nothing removed. Pass {self.YES_OPTION} to remove without asking."
                )
                self.logger.warning("No terminal to ask, and %s was not given.", self.YES_OPTION)
                return ExitCode.FAILURE

    def _unlink(self, root: Path, paths: List[str]) -> Tuple[List[str], List[str]]:
        """Delete files, keeping the ones that cannot be deleted.

        Args:
            root (Path): The root of the scope.
            paths (List[str]): The paths to delete.

        Returns:
            Tuple[List[str], List[str]]: The paths removed and the paths kept.
        """
        removed: List[str] = []
        kept: List[str] = []
        for path in paths:
            try:
                (root / path).unlink(missing_ok=True)
            except OSError as error:
                self.logger.warning("Kept %s after %s.", path, type(error).__name__)
                self.console.line(LineKind.FAILED, f"Cannot remove {path}.")
                kept.append(path)
                continue
            self.logger.debug("Removed %s.", path)
            removed.append(path)
        return removed, kept

    def _prune(self, root: Path, paths: List[str]) -> None:
        """Remove the folders the removed files leave empty, deepest first, never the root.

        Args:
            root (Path): The root of the scope.
            paths (List[str]): The paths of the removed files.
        """
        folders: Set[Path] = set()
        for path in paths:
            parent = (root / path).parent
            while parent != root and parent.is_relative_to(root):
                folders.add(parent)
                parent = parent.parent
        for folder in sorted(folders, key=lambda item: len(item.parts), reverse=True):
            try:
                folder.rmdir()
            except OSError:
                self.logger.debug("Kept the folder %s.", folder)
                continue
            self.logger.debug("Removed the empty folder %s.", folder)

    def _purge(self, root: Path) -> None:
        """Remove the overrides folder when asked to.

        Args:
            root (Path): The root of the scope.
        """
        folder = OverrideFolder(root).path
        if not self.purge_overrides:
            self.logger.debug("Kept the overrides folder.")
            return
        if folder.exists():
            shutil.rmtree(folder)
            self.logger.info("Removed the overrides folder %s.", folder)

    def _update_manifest(self, root: Path, manifest: Manifest, kept: List[str]) -> None:
        """Delete the manifest when nothing is left, or save it with the entries kept.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest read at the start.
            kept (List[str]): The paths still managed.
        """
        location = ManifestFile().location(root)
        if kept:
            files = [entry for entry in manifest.files if entry.path in kept]
            ManifestFile().save(manifest.model_copy(update={"files": files}), location)
            return
        location.unlink(missing_ok=True)
        try:
            location.parent.rmdir()
        except OSError:
            self.logger.debug("Kept the folder %s.", location.parent)
        self.logger.info("Removed the manifest %s.", location)

    def _remove(
        self, root: Path, manifest: Manifest, removable: List[str], confirmed: List[str], missing: List[str]
    ) -> Tuple[int, List[str]]:
        """Back up, remove, prune and update the manifest.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.
            removable (List[str]): The untouched managed files.
            confirmed (List[str]): The edited files to remove, after a backup.
            missing (List[str]): The managed files already gone.

        Returns:
            Tuple[int, List[str]]: The number of files removed and the paths kept.
        """
        stamp = datetime.now(UTC).strftime(self.BACKUP_STAMP_FORMAT)
        if confirmed:
            BackupFolder(root).save(confirmed, stamp)
        removed, failed = self._unlink(root, [*removable, *confirmed])
        self._prune(root, [*removed, *missing])
        self._purge(root)
        everything = {entry.path for entry in manifest.files}
        kept = sorted(everything - set(removed) - set(missing))
        self._update_manifest(root, manifest, kept)
        self.logger.info("Removed %d files, kept %d, %d failed.", len(removed), len(kept), len(failed))
        return len(removed), kept

    ############################
    # Publicly Exposed Methods #
    ############################

    def uninstall(self) -> ExitCode:
        """Uninstall the harness from one scope.

        Returns:
            ExitCode: ``SUCCESS`` when every managed file was removed or there was nothing to do, ``FAILURE`` when a
                file was kept or the removal was not confirmed.

        Raises:
            SELifecycleScopeMissing: If no scope was given.
        """
        if self.scope is None:
            cause = self._installed_scopes()
            self.logger.error("No scope was given to uninstall.")
            raise SELifecycleScopeMissing(cause, "Pass --scope project or --scope global.")
        root = self.roots.of(self.scope)
        manifest = self._read(root)
        if manifest is None:
            self.console.line(LineKind.INFORMATION, f"Nothing is installed in the {self.scope.value} scope.")
            self.logger.info("No manifest in the %s scope.", self.scope.value)
            return ExitCode.SUCCESS
        self._check_inside(root, manifest)
        preview, removable, drifted, missing = self._preview(root, manifest)
        PreviewScreen(self.console).display(preview, self.COMMAND)
        if self.dry_run:
            self.logger.info("Dry run: nothing was removed.")
            return ExitCode.SUCCESS
        confirmed = self._confirmed_drifted(drifted)
        stop = self._approved(removable, confirmed)
        if stop is not None:
            return stop
        count, kept = self._remove(root, manifest, removable, confirmed, missing)
        self.console.line(LineKind.DONE, f"Removed: {count} files. Kept: {len(kept)}.")
        for path in kept:
            self.console.line(LineKind.WARNING, f"Kept {path}")
        return ExitCode.FAILURE if kept else ExitCode.SUCCESS
