from __future__ import annotations

# Standard library imports
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.engine.managed.exception import SESettingsFileError
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.approval.repository.repository import OwnRepositoryGuard
from hscaffold.module.lifecycle.backup.backup import BackupFolder
from hscaffold.module.lifecycle.exception import SELifecyclePathOutsideScope, SELifecycleScopeMissing
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview


class Uninstall(LifecycleFlow):
    """Remove the engine's files of one scope, then the folders they leave empty, then the manifest.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        REMOVE_QUESTION (ClassVar[str]): The question asked once, before anything is removed.
        REMOVE_EDITED_QUESTION (ClassVar[str]): The question asked for each file edited by hand.
        MANAGED (ClassVar[str]): The reason of an untouched managed file.
        EDITED_BY_HAND (ClassVar[str]): The reason of a managed file edited by hand.
        TEAM_OWNED (ClassVar[str]): The reason of a file the team owns.
        HARNESS_KEYS (ClassVar[str]): The reason of an untouched file managed key by key.
        roots (ScopeRoots): The root folder of each scope.
        scope (Optional[AiToolScope]): The scope to uninstall, ``None`` when the person gave none.
        dry_run (bool): Whether to list the files and remove nothing.
        assume_yes (bool): Whether the removal is confirmed without a question.
        purge_overrides (bool): Whether the overrides folder is removed too.
        console (TerminalConsole): The console everything is printed through.
        guard (OwnRepositoryGuard): The guard that refuses the engine's own repository with dogfooding off.
        key_files (KeyManagedFile): The checker and cleaner of the key-managed files.
        logger (Logger): The logger of the flow.

    Notes:
        - **Only the engine's files of the manifest are removed**, never ``harness.yaml``, the other scope or any
          other file.
        - **A team-owned file is shown as kept**, and never checked for drift, asked about, backed up or removed.
          Its entry leaves only with the manifest, once no engine entry is left.
        - **A manifest entry is checked before anything is removed**: a path that leaves the root is refused.
        - **A file edited by hand is kept unless the person confirms it, and it is backed up first.**
        - **Only the harness's keys leave a key-managed file**, which is deleted when no other key remains, or when
          it holds only the harness's part, even one with no key. Its entry leaves the manifest either way, and a
          harness key changed by hand stays in the file.
        - Nothing is logged of a file but its path.
    """

    COMMAND: ClassVar[str] = "uninstall"
    REMOVE_QUESTION: ClassVar[str] = "Remove these files?"
    REMOVE_EDITED_QUESTION: ClassVar[str] = (
        "Remove {path}? It was edited by hand. A backup is saved to .hscaffold/backups/."
    )
    MANAGED: ClassVar[str] = "managed file"
    EDITED_BY_HAND: ClassVar[str] = "edited by hand"
    TEAM_OWNED: ClassVar[str] = "team-owned, left in place"
    HARNESS_KEYS: ClassVar[str] = "harness keys only"

    def __init__(
        self,
        roots: ScopeRoots,
        scope: Optional[AiToolScope] = None,
        dry_run: bool = False,
        assume_yes: bool = False,
        purge_overrides: bool = False,
        console: Optional[TerminalConsole] = None,
        key_files: Optional[KeyManagedFile] = None,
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
            key_files (Optional[KeyManagedFile]): The handler of the key-managed files, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(roots, scope, console)
        self.logger = logger if logger else getLogger(__name__)
        self.dry_run = dry_run
        self.assume_yes = assume_yes
        self.purge_overrides = purge_overrides
        self.guard = OwnRepositoryGuard()
        self.key_files = key_files if key_files else KeyManagedFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _installed_scopes(self) -> str:
        """Build the cause of a missing scope, naming the scopes that are installed.

        Returns:
            str: The sentence that lists the installed scopes.
        """
        installed = [scope.value for scope in self.SCOPES if self._has_manifest(scope)]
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

    def _keys_of(self, manifest: Manifest) -> Dict[str, List[ManagedKey]]:
        """Map each engine file managed key by key to the keys the harness wrote.

        Args:
            manifest (Manifest): The manifest of the scope.

        Returns:
            Dict[str, List[ManagedKey]]: The keys by path, without the files managed whole.
        """
        keys = {entry.path: entry.keys for entry in manifest.engine_files if entry.keys is not None}
        self.logger.debug("Found %d key-managed files.", len(keys))
        return keys

    def _holds_only_harness(self, root: Path, path: str, digest: str) -> bool:
        """Tell whether a key-managed file holds the harness's part and nothing else.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root.
            digest (str): The digest of the harness's part that the manifest entry holds.

        Returns:
            bool: True when the file exists and its content has that digest.

        Raises:
            OSError: If the file cannot be read.
            SESettingsFileError: If the file cannot be parsed.
        """
        file = root / path
        if not file.is_file():
            self.logger.debug("%s is absent.", path)
            return False
        only = self.key_files.digest(self.key_files.part(path, file.read_bytes())) == digest
        self.logger.debug("%s holds only the harness's part: %s.", path, only)
        return only

    def _preview(self, root: Path, manifest: Manifest) -> Tuple[ChangePreview, List[str], List[str], List[str]]:
        """Build the preview of the removal and sort the files.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            Tuple[ChangePreview, List[str], List[str], List[str]]: The preview, the paths to remove, the drifted
                paths and the paths already missing.
        """
        keys = self._keys_of(manifest)
        report = DriftCheck(
            root,
            {entry.path: entry.hash for entry in manifest.engine_files},
            keys=keys,
            key_files=self.key_files,
        ).check()
        problems = {
            finding.path for finding in report.findings if finding.state in (DriftState.DRIFTED, DriftState.UNREADABLE)
        }
        missing = {finding.path for finding in report.findings if finding.state == DriftState.MISSING}
        removable = sorted(entry.path for entry in manifest.engine_files if entry.path not in problems | missing)
        drifted = sorted(problems)
        changes = [
            FileChange(path=path, kind=ChangeKind.REMOVED, reason=self.HARNESS_KEYS if path in keys else self.MANAGED)
            for path in removable
        ]
        changes += [FileChange(path=path, kind=ChangeKind.DRIFTED, reason=self.EDITED_BY_HAND) for path in drifted]
        changes += [
            FileChange(path=entry.path, kind=ChangeKind.KEPT, reason=self.TEAM_OWNED) for entry in manifest.team_files
        ]
        preview = ChangePreview(
            scope=manifest.scope,
            manifest=self._manifest_location(),
            changes=changes,
        )
        self.logger.debug(
            "Planned %d removals, %d edited files and %d team-owned files.",
            len(removable),
            len(drifted),
            len(manifest.team_files),
        )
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

    def _unlink(
        self, root: Path, paths: List[str], keys: Dict[str, List[ManagedKey]], digests: Dict[str, str]
    ) -> Tuple[List[str], List[str]]:
        """Delete files, or the harness's keys of a key-managed one, keeping the ones that cannot be changed.

        Args:
            root (Path): The root of the scope.
            paths (List[str]): The paths to delete.
            keys (Dict[str, List[ManagedKey]]): The keys of each key-managed path.
            digests (Dict[str, str]): The manifest hash of each path.

        Returns:
            Tuple[List[str], List[str]]: The paths no longer managed and the paths kept.
        """
        removed: List[str] = []
        kept: List[str] = []
        for path in paths:
            try:
                if path in keys and not self._holds_only_harness(root, path, digests[path]):
                    self.key_files.uninstall(root, path, keys[path])
                else:
                    (root / path).unlink(missing_ok=True)
            except (OSError, SESettingsFileError) as error:
                self.logger.warning("Kept %s after %s.", path, type(error).__name__)
                self.console.line(LineKind.FAILED, f"Cannot remove {path}.")
                kept.append(path)
                continue
            self.logger.debug("Removed the harness's part of %s.", path)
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
        """Delete the manifest when no engine entry is left, or save it with the entries kept.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest read at the start.
            kept (List[str]): The paths of the engine's files still managed.
        """
        location = ManifestFile().location(root)
        if kept:
            files = [entry for entry in manifest.files if entry.is_team_owned or entry.path in kept]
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
            Tuple[int, List[str]]: The number of files deleted and the paths of the engine's files kept.
        """
        stamp = self._backup_stamp()
        if confirmed:
            BackupFolder(root).save(confirmed, stamp)
        digests = {entry.path: entry.hash for entry in manifest.engine_files}
        removed, failed = self._unlink(root, [*removable, *confirmed], self._keys_of(manifest), digests)
        self._prune(root, [*removed, *missing])
        self._purge(root)
        everything = {entry.path for entry in manifest.engine_files}
        kept = sorted(everything - set(removed) - set(missing))
        self._update_manifest(root, manifest, kept)
        deleted = sum(not (root / path).exists() for path in removed)
        self.logger.info("Removed %d files, kept %d, %d failed.", deleted, len(kept), len(failed))
        return deleted, kept

    ############################
    # Publicly Exposed Methods #
    ############################

    async def uninstall(self) -> ExitCode:
        """Uninstall the harness from one scope.

        Returns:
            ExitCode: ``SUCCESS`` when every file of the engine was removed or there was nothing to do, ``FAILURE``
                when one was kept or the removal was not confirmed.

        Raises:
            SELifecycleScopeMissing: If no scope was given.
            SELifecycleDogfoodingOff: If the project is the engine's own repository with dogfooding off.
        """
        if self.scope is None:
            cause = self._installed_scopes()
            self.logger.error("No scope was given to uninstall.")
            raise SELifecycleScopeMissing(cause, "Pass --scope project or --scope global.")
        if self.scope == AiToolScope.PROJECT:
            await self.guard.check(self.roots.project)
        root = self.roots.of(self.scope)
        manifest = self._read_manifest(root)
        if manifest is None:
            self.console.line(LineKind.INFORMATION, f"Nothing is installed in the {self.scope.value} scope.")
            self.logger.info("No manifest in the %s scope.", self.scope.value)
            return ExitCode.SUCCESS
        self._check_inside(root, manifest)
        preview, removable, drifted, missing = self._preview(root, manifest)
        UpgradePreview(self.COMMAND, self.console).display(preview)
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
