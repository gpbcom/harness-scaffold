from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, Dict, List, Mapping, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.drift.owned.owned import OwnedFileReview
from hscaffold.engine.managed.exception import SEGenerationFileUnwritable, SESettingsFileError
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.merge.exception import SEMergeBaseUnreadable
from hscaffold.engine.managed.override.merge.folder import MergeBaseFolder
from hscaffold.engine.managed.override.merge.merge import ThreeWayMerge
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.merge.enums import OverlapChoice
from hscaffold.model.engine.managed.merge.merge import FileMerge
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.override import Override
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.approval.repository.repository import OwnRepositoryGuard
from hscaffold.module.lifecycle.backup.backup import BackupFolder
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.lifecycle.own.clash.clash import NameClashResolver
from hscaffold.module.lifecycle.own.entry.entry import OwnedEntry
from hscaffold.module.lifecycle.own.folder.folder import ToolFolderSet
from hscaffold.module.lifecycle.upgrade.diff.diff import UpgradeDiff
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class Upgrade(LifecycleFlow):
    """The flow behind ``hscaffold upgrade``: preview the changes, merge the overrides, confirm, then write.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        WRITE_QUESTION (ClassVar[str]): The question that asks to write the changes.
        REPLACE_QUESTION (ClassVar[str]): The question that asks to replace a file edited by hand.
        NO_TOOL (ClassVar[str]): The sentence printed when no AI tool is configured.
        UNATTENDED (ClassVar[str]): The sentence printed when nothing is written for lack of a terminal.
        DECLINED (ClassVar[str]): The sentence printed when the person declines.
        MERGE_QUESTION (ClassVar[str]): The question that asks to merge the engine's changes into an override.
        OVERLAP_QUESTION (ClassVar[str]): The question that asks whose text to keep at an overlap.
        OVERLAP_KEPT (ClassVar[str]): The sentence printed when ``--yes`` kept the team's text at an overlap.
        RENAMED (ClassVar[str]): The sentence printed for each file of the team renamed out of the way.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        scope (Optional[AiToolScope]): The only scope to upgrade, or ``None`` for every scope of the tools.
        dry_run (bool): Whether to show the changes and write nothing.
        assume_yes (bool): Whether to write without asking, skipping every file edited by hand.
        lookup (AdapterLookup): The adapters of the configuration.
        console (TerminalConsole): The console everything is printed and asked through.
        approval (WriteApproval): The approval of the write, ``--yes`` included.
        guard (OwnRepositoryGuard): The guard that refuses the engine's own repository with dogfooding off.
        screen (UpgradePreview): The screen that prints the preview and the merges.
        resolver (ThreeWayMerge): The three-way merge of an override, its base and the engine's new render.
        key_files (KeyManagedFile): The catalogue and the merge of the files managed key by key.
        logger (Logger): Logger instance.

    Notes:
        - **A file edited by hand is never overwritten unless the person confirms that file**, and a backup is saved.
        - A key-managed file of the manifest is merged key by key instead, the team's keys kept, without a question.
        - **No file content is logged**, only paths and counts.
        - What a tool lacks of the pinned packs is printed as a warning, on a dry run and an up-to-date scope too.
        - A second run on the same input changes nothing.
        - **The override file under ``.hscaffold/overrides/`` is never written**, only the managed file.
        - A base is recorded only with a confirmed write.
        - **A team-owned file is never removed or written**, unless the person chooses at a name clash
          to rename it, keep it as an override or replace it after its backup.
    """

    COMMAND: ClassVar[str] = "upgrade"
    WRITE_QUESTION: ClassVar[str] = "Write the changes?"
    REPLACE_QUESTION: ClassVar[str] = "Replace {path}? A backup is saved to .hscaffold/backups/."
    NO_TOOL: ClassVar[str] = "No AI tool is configured in harness.yaml: nothing to upgrade."
    UNATTENDED: ClassVar[str] = (
        "Nothing written: no terminal to confirm. Run hscaffold upgrade --yes to write the changes."
    )
    DECLINED: ClassVar[str] = "Nothing written."
    MERGE_QUESTION: ClassVar[str] = "Merge the engine's changes into {path}?"
    OVERLAP_QUESTION: ClassVar[str] = "Line {line} of {path}: keep your text or take the engine's?"
    OVERLAP_KEPT: ClassVar[str] = "Kept your text where the engine's change overlaps it: {path}."
    RENAMED: ClassVar[str] = "Renamed {path} to {renamed_to}."

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        scope: Optional[AiToolScope] = None,
        dry_run: bool = False,
        assume_yes: bool = False,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        key_files: Optional[KeyManagedFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the upgrade.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the running engine.
            scope (Optional[AiToolScope]): The only scope to upgrade, or ``None`` for every scope of the tools.
            dry_run (bool): Whether to show the changes and write nothing.
            assume_yes (bool): Whether to write without asking.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            key_files (Optional[KeyManagedFile]): The files managed key by key, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, scope, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.dry_run = dry_run
        self.assume_yes = assume_yes
        self.approval = WriteApproval(self.console, assume_yes)
        self.guard = OwnRepositoryGuard()
        self.lookup = lookup if lookup else AdapterLookup()
        self.screen = UpgradePreview(self.COMMAND, self.console)
        self.resolver = ThreeWayMerge()
        self.key_files = key_files if key_files else KeyManagedFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _reviewed(self, root: Path, manifest: Optional[Manifest]) -> Optional[Manifest]:
        """Scan the changed team-owned files again, ask about their findings and save the answered hashes.

        Args:
            root (Path): The root of the scope.
            manifest (Optional[Manifest]): The manifest read before.

        Returns:
            Optional[Manifest]: The manifest to go on with, unchanged on a dry run or before the first generation.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer.
            SEManifestFileUnwritable: When the manifest cannot be saved.
        """
        if manifest is None or self.dry_run:
            self.logger.debug("Reviewed no team-owned file.")
            return manifest
        reviewed = OwnedFileReview(root, self.console).review(manifest)
        if reviewed != manifest:
            ManifestFile().save(reviewed, ManifestFile().location(root))
            self.logger.info("Saved the reviewed manifest.")
        return reviewed

    def _settle(
        self,
        root: Path,
        manifest: Manifest,
        clashes: Sequence[NameClash],
        names: NameClashResolver,
        folders: Sequence[str],
    ) -> None:
        """Apply the choice of each clash on the disk and in the manifest, before the harness's files are written.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.
            clashes (Sequence[NameClash]): The clashes with their choice.
            names (NameClashResolver): The resolver that moves the team's files.
            folders (Sequence[str]): The folders of the chosen tools.

        Raises:
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEOwnClashUnmovable: When a file cannot be renamed or copied.
            SEManifestFileUnwritable: When the manifest cannot be saved.
        """
        present = {entry.path for entry in manifest.team_files if (root / entry.path).is_file()}
        replaced = [clash.path for clash in clashes if clash.choice is ClashChoice.REPLACE]
        BackupFolder(root).save(replaced, self._backup_stamp())
        moved = names.move(clashes)
        dropped = {clash.path for clash in clashes} | {path for path in present if not (root / path).is_file()}
        entries = {entry.path: entry for entry in manifest.files if entry.path not in dropped}
        for path in moved:
            entries[path] = OwnedEntry().build(path, (root / path).read_bytes(), folders)
        files = [entries[path] for path in sorted(entries)]
        ManifestFile().save(manifest.model_copy(update={"files": files}), ManifestFile().location(root))
        for clash in clashes:
            if clash.choice is ClashChoice.RENAME:
                line = self.RENAMED.format(path=clash.path, renamed_to=clash.renamed_to)
                self.console.line(LineKind.INFORMATION, line)
        self.logger.info("Settled %d clashes, %d files moved.", len(clashes), len(moved))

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

    def _on_disk(self, root: Path, path: str) -> Optional[str]:
        """Read a managed file as UTF-8 text.

        Args:
            root (Path): The root of the scope.
            path (str): The path of the file, relative to the root.

        Returns:
            Optional[str]: The text, or ``None`` when the file is absent or not UTF-8.
        """
        try:
            return (root / path).read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            self.logger.debug("Cannot read %s as text.", path)
            return None

    def _normalised(self, text: str) -> str:
        """Normalise the line ends of a text to a line feed.

        Args:
            text (str): The text.

        Returns:
            str: The text with line feed line ends.
        """
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def _parsable(self, path: str, content: str) -> bool:
        """Tell whether the text of an override can be merged for its file type.

        Args:
            path (str): The managed file's path.
            content (str): The text of the override.

        Returns:
            bool: ``False`` for a ``.json`` file whose override is not valid JSON, which is warned about.
        """
        if not path.lower().endswith(".json"):
            return True
        try:
            json.loads(content)
        except ValueError:
            self.logger.warning("Skipped the merge of %s, whose override is not valid JSON.", path)
            return False
        return True

    def _three_way(self, folder: OverrideFolder, path: str) -> Optional[Override]:
        """Read the override of a path and keep it only when it is three-way.

        Args:
            folder (OverrideFolder): The overrides folder of the scope.
            path (str): The managed file's path.

        Returns:
            Optional[Override]: The override, or ``None`` when absent, not three-way or invalid.
        """
        try:
            override = folder.read(path)
        except SEOverrideInvalid:
            self.logger.warning("Skipped the override of %s, which is invalid.", path)
            return None
        if override is None:
            return None
        match override.mode:
            case OverrideMode.THREE_WAY:
                return override
            case _:
                self.logger.debug("The override of %s is not three-way.", path)
                return None

    def _key_merged(self, root: Path, path: str, content: bytes) -> Optional[bytes]:
        """Give the bytes a write would leave in a key-managed file on disk, without touching it.

        Args:
            root (Path): The root of the scope.
            path (str): The path of the file, relative to the root.
            content (bytes): The rendered content.

        Returns:
            Optional[bytes]: The merged bytes, or ``None`` when the file is managed whole, is absent
                or cannot be merged.

        Raises:
            SESettingsSpecUnreadable: When the catalogue of the key-managed files cannot be read.

        Notes:
            - The merge runs on a copy in a temporary folder, removed afterwards.
        """
        target = root / path
        if self.key_files.spec(path) is None or not target.is_file():
            self.logger.debug("No merged text for %s.", path)
            return None
        try:
            with TemporaryDirectory() as folder:
                copy = Path(folder) / path
                copy.parent.mkdir(parents=True, exist_ok=True)
                copy.write_bytes(target.read_bytes())
                self.key_files.write(Path(folder), self.key_files.part(path, content))
                merged = copy.read_bytes()
        except (OSError, SESettingsFileError) as error:
            self.logger.warning("Cannot merge %s: %s.", path, type(error).__name__)
            return None
        self.logger.debug("Merged %s for the preview.", path)
        return merged

    def _compare(
        self,
        root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        overrides: OverrideReport,
        manifest: Optional[Manifest],
    ) -> ChangePreview:
        """Build the preview of a scope, a key-managed file compared with its merged text.

        Args:
            root (Path): The root of the scope.
            scope (AiToolScope): The scope.
            files (Sequence[Tuple[ManagedFile, bytes]]): Each rendered file with its content.
            overrides (OverrideReport): The report of the override merge.
            manifest (Optional[Manifest]): The manifest read before.

        Returns:
            ChangePreview: The preview.

        Raises:
            SESettingsSpecUnreadable: When the catalogue of the key-managed files cannot be read.

        Notes:
            - A team-owned file is compared with its render, as it is never written.
            - A key-managed file of the manifest is never drifted, since its merge keeps the team's keys.
        """
        shown: List[Tuple[ManagedFile, bytes]] = []
        merged: Set[str] = set()
        for file, content in files:
            owned = manifest is not None and manifest.is_team_owned(file.path)
            text = None if owned else self._key_merged(root, file.path, content)
            if text is not None:
                merged.add(file.path)
            shown.append((file, content if text is None else text))
        preview = UpgradeDiff(root).compare(scope, shown, overrides, manifest, self.engine_version)
        changes: List[FileChange] = []
        for change in preview.changes:
            if change.path in merged and change.reason == UpgradeDiff.EDITED_BY_HAND:
                applied = change.path in overrides.applied
                reason = UpgradeDiff.OVERRIDE_APPLIED if applied else UpgradeDiff.TEMPLATE_CHANGED
                changes.append(FileChange(path=change.path, kind=ChangeKind.CHANGED, reason=reason))
            else:
                changes.append(change)
        self.logger.debug("Compared %d key-managed files merged.", len(merged))
        return preview.model_copy(update={"changes": changes})

    def _switched(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest]) -> List[str]:
        """List the files that were managed whole and are now merged key by key.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): Each rendered file with its content.
            manifest (Optional[Manifest]): The manifest read before.

        Returns:
            List[str]: The paths, in the order of the manifest.

        Raises:
            SESettingsSpecUnreadable: When the catalogue of the key-managed files cannot be read.
        """
        rendered = {file.path for file, _ in files}
        found = [
            entry.path
            for entry in (manifest.files if manifest else [])
            if entry.keys is None
            and not entry.is_team_owned
            and entry.path in rendered
            and self.key_files.spec(entry.path) is not None
        ]
        self.logger.debug("%d files switch to key by key.", len(found))
        return found

    def _offered(
        self,
        root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        overrides: OverrideReport,
        raw: Mapping[str, str],
        manifest: Optional[Manifest],
        preview: ChangePreview,
        folder: OverrideFolder,
    ) -> Tuple[List[Tuple[ManagedFile, bytes]], List[FileMerge], ChangePreview]:
        """Find the merges to offer, and show the merges already taken as unchanged files.

        Args:
            root (Path): The root of the scope.
            scope (AiToolScope): The scope.
            files (Sequence[Tuple[ManagedFile, bytes]]): Each rendered file with its content.
            overrides (OverrideReport): The report of the override merge.
            raw (Mapping[str, str]): The raw render of the scope, by path.
            manifest (Optional[Manifest]): The manifest read before.
            preview (ChangePreview): The preview of the files as rendered.
            folder (OverrideFolder): The overrides folder of the scope.

        Returns:
            Tuple[List[Tuple[ManagedFile, bytes]], List[FileMerge], ChangePreview]: The files, the merges to offer
                and the preview to show.

        Notes:
            - A merge with an overlap is always offered, since its resolution on the team's side equals the override.
        """
        drifted = {change.path for change in preview.drifted}
        offered: List[FileMerge] = []
        taken: Dict[str, bytes] = {}
        for merge in self.merges(root, folder, raw):
            if merge.path in drifted:
                self.logger.debug("Skipped the merge of %s, which was edited by hand.", merge.path)
                continue
            if manifest and manifest.is_team_owned(merge.path):
                self.logger.debug("Skipped the merge of %s, which the team owns.", merge.path)
                continue
            text = self.resolver.resolve(merge)
            written = self._key_merged(root, merge.path, text.encode("utf-8"))
            current = text if written is None else written.decode("utf-8-sig", errors="replace")
            if not merge.has_overlap and self._on_disk(root, merge.path) == current:
                taken[merge.path] = text.encode("utf-8")
            else:
                offered.append(merge)
        if not taken:
            return list(files), offered, preview
        shown = [(file, taken.get(file.path, content)) for file, content in files]
        again = self._compare(root, scope, shown, overrides, manifest)
        self.logger.debug("Found %d merges already taken.", len(taken))
        return shown, offered, again

    def _choices(self, merge: FileMerge) -> List[OverlapChoice]:
        """Ask whose text to keep at each overlap of a merge.

        Args:
            merge (FileMerge): The merge.

        Returns:
            List[OverlapChoice]: The choice of each overlap, in order.
        """
        choices: List[OverlapChoice] = []
        for hunk in merge.overlaps:
            self.screen.display_overlap(merge, hunk)
            question = self.OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path)
            options = [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value]
            answer = ChoicePrompt(
                self.console, question, self.YES_OPTION, options, default=OverlapChoice.TEAM.value
            ).ask()
            choices.append(OverlapChoice(answer))
        self.logger.debug("Asked %d overlaps of %s.", len(choices), merge.path)
        return choices

    def _resolved(self, offered: Sequence[FileMerge]) -> Dict[str, str]:
        """Ask for each offered merge, and resolve the accepted ones.

        Args:
            offered (Sequence[FileMerge]): The merges to offer, in path order.

        Returns:
            Dict[str, str]: The resolved text of each accepted merge, by path.
        """
        accepted: Dict[str, str] = {}
        for merge in offered:
            question = self.MERGE_QUESTION.format(path=merge.path)
            match ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask():
                case ConfirmAnswer.YES:
                    accepted[merge.path] = self.resolver.resolve(merge, self._choices(merge))
                case _:
                    self.screen.display_unmerged(merge)
        self.logger.debug("Accepted %d of %d merges.", len(accepted), len(offered))
        return accepted

    def _team_side(self, offered: Sequence[FileMerge]) -> Tuple[Dict[str, str], bool]:
        """Take every offered merge with every overlap on the team's side.

        Args:
            offered (Sequence[FileMerge]): The merges to offer.

        Returns:
            Tuple[Dict[str, str], bool]: The resolved text of each merge by path, and whether an overlap was kept.
        """
        kept = False
        for merge in offered:
            if merge.has_overlap:
                self.console.line(LineKind.WARNING, self.OVERLAP_KEPT.format(path=merge.path))
                kept = True
        self.logger.debug("Took %d merges on the team's side.", len(offered))
        return {merge.path: self.resolver.resolve(merge) for merge in offered}, kept

    def _apply(
        self,
        root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        preview: ChangePreview,
        replaced: Sequence[str],
        manifest: Optional[Manifest],
        merged: Mapping[str, str],
        raw: Mapping[str, str],
        folder: OverrideFolder,
        clashes: Sequence[NameClash],
        names: NameClashResolver,
        folders: Sequence[str],
    ) -> str:
        """Write the changes of one scope.

        Args:
            root (Path): The root of the scope.
            scope (AiToolScope): The scope.
            files (Sequence[Tuple[ManagedFile, bytes]]): Each rendered file with its content.
            preview (ChangePreview): The preview of the scope.
            replaced (Sequence[str]): The drifted paths the person chose to replace.
            manifest (Optional[Manifest]): The manifest read before.
            merged (Mapping[str, str]): The resolved text of each accepted merge, by path.
            raw (Mapping[str, str]): The raw render of the scope, by path.
            folder (OverrideFolder): The overrides folder of the scope.
            clashes (Sequence[NameClash]): The clashes with their choice, empty when there is none.
            names (NameClashResolver): The resolver of the clashes of the scope.
            folders (Sequence[str]): The folders of the chosen tools.

        Returns:
            str: The sentence that says what was written.

        Raises:
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
            SEMergeBaseUnwritable: When a merge base cannot be saved.
            SEOwnClashUnmovable: When a clashing file of the team cannot be renamed or copied.
            SEManifestFileUnwritable: When the manifest cannot be saved.
        """
        kinds = {change.path: change.kind for change in preview.changes}
        removed_paths = [change.path for change in preview.changes if change.kind == ChangeKind.REMOVED]
        BackupFolder(root).save(replaced, self._backup_stamp())
        removed = self._remove(root, removed_paths)
        if removed_paths and manifest is not None:
            kept = [entry for entry in manifest.files if entry.path not in set(removed_paths)]
            manifest = manifest.model_copy(update={"files": kept})
            ManifestFile().save(manifest, ManifestFile().location(root))
        if clashes and manifest is not None:
            self._settle(root, manifest, clashes, names, folders)
        settled = {clash.path for clash in clashes}
        batch = [
            (file, merged[file.path].encode("utf-8") if file.path in merged else content)
            for file, content in files
            if kinds[file.path] in (ChangeKind.ADDED, ChangeKind.CHANGED, ChangeKind.UNCHANGED)
            or file.path in replaced
            or file.path in settled
        ]
        batch = names.batch(batch, clashes)
        Generation(root, scope, self.engine_version, key_files=self.key_files).generate(batch)
        self.save_missing_bases(root, folder, raw)
        written = len([file for file, _ in batch if kinds[file.path] != ChangeKind.UNCHANGED])
        skipped = len(preview.drifted) - len(replaced)
        count = len([file for file, _ in batch if file.path in merged])
        self.logger.info("Wrote %d files, removed %d, skipped %d, merged %d.", written, removed, skipped, count)
        sentence = f"Written: {written} files. Removed: {removed}. Skipped: {skipped}. Manifest updated."
        return f"{sentence} Merged: {count}." if count else sentence

    def _show_lacks(self, renderer: ScopeRender, config: HarnessConfig) -> None:
        """Print what each tool of a scope lacks of the pinned packs, one warning line per lack.

        Args:
            renderer (ScopeRender): The renderer of the scope.
            config (HarnessConfig): The validated configuration.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read.
            SEAdapterError: If the hook mapping neither wires nor lacks an event.
        """
        shown = 0
        for adapter in self.lookup.ai_tools(config, renderer.scope, self.scope):
            for lack in renderer.files.lacks(adapter):
                self.console.line(LineKind.WARNING, lack.message)
                shown += 1
        self.logger.info("Showed %d lacks of the packs for the %s scope.", shown, renderer.scope.value)

    def _upgrade_scope(self, config: HarnessConfig, scope: AiToolScope) -> ExitCode:
        """Preview, confirm and write one scope.

        Args:
            config (HarnessConfig): The validated configuration.
            scope (AiToolScope): The scope to upgrade.

        Returns:
            ExitCode: ``FAILURE`` when a drifted file was skipped, nothing was written for lack of a terminal
                or ``--yes`` kept the team's text at an overlap.

        Raises:
            SELifecycleManifestUnreadable: When the manifest cannot be read.
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
            SEMergeBaseUnwritable: When a merge base cannot be saved.
            SEOwnClashUnmovable: When a clashing file of the team cannot be handled.
            SEManifestFileUnwritable: When the manifest cannot be saved.
            SETerminalNonInteractiveError: When the input ends before an answer.
        """
        root = self.roots.of(scope)
        manifest = self._reviewed(root, self._read_manifest(root))
        renderer = ScopeRender(root, scope, self.lookup)
        files, overrides = renderer.render(config, self.scope)
        raw = {file.path: file.text for file in renderer.render_raw(config, self.scope)}
        folder = renderer.packs.overrides(config, root)
        preview = self._compare(root, scope, files, overrides, manifest)
        files, offered, preview = self._offered(root, scope, files, overrides, raw, manifest, preview, folder)
        self.screen.display(preview)
        switched = self._switched(files, manifest)
        self.screen.display_key_switch(switched)
        self.screen.display_merges(offered)
        self._show_lacks(renderer, config)
        names = NameClashResolver(root, self.console)
        folders = ToolFolderSet(self.lookup).folders(config, scope)
        found = names.find(files, manifest, folders)
        clashes = [clash for clash in found if manifest and manifest.is_team_owned(clash.path)]
        if self.dry_run or (preview.is_up_to_date and not offered and not clashes and not switched):
            self.logger.info("Wrote nothing for the %s scope.", scope.value)
            return ExitCode.SUCCESS
        replaced: List[str] = []
        merged: Dict[str, str] = {}
        kept = False
        if not self.assume_yes:
            for change in self._replaceable(preview, {file.path for file, _ in files}):
                question = self.REPLACE_QUESTION.format(path=change.path)
                if ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask() == ConfirmAnswer.YES:
                    replaced.append(change.path)
            merged = self._resolved(offered)
        else:
            merged, kept = self._team_side(offered)
        chosen = (names.ask(clashes, self.assume_yes) or []) if clashes else []
        answer = self.approval.confirm(self.WRITE_QUESTION)
        match answer:
            case ConfirmAnswer.UNATTENDED:
                self.console.line(LineKind.WARNING, self.UNATTENDED)
                return ExitCode.FAILURE
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, self.DECLINED)
                return ExitCode.SUCCESS
            case ConfirmAnswer.YES:
                sentence = self._apply(
                    root, scope, files, preview, replaced, manifest, merged, raw, folder, chosen, names, folders
                )
                self.console.line(LineKind.DONE, sentence)
        return ExitCode.FAILURE if kept or len(preview.drifted) > len(replaced) else ExitCode.SUCCESS

    ############################
    # Publicly Exposed Methods #
    ############################

    def merges(self, root: Path, folder: OverrideFolder, raw: Mapping[str, str]) -> List[FileMerge]:
        """Merge each three-way override with its base and the new raw render.

        Args:
            root (Path): The root of the scope.
            folder (OverrideFolder): The overrides folder of the scope.
            raw (Mapping[str, str]): The raw render of the scope, by path.

        Returns:
            List[FileMerge]: The merges of the paths whose base differs from the raw render, sorted by path.

        Notes:
            - It only reads.
        """
        bases = MergeBaseFolder(root)
        found: List[FileMerge] = []
        for path in sorted(raw):
            override = self._three_way(folder, path)
            if override is None or not self._parsable(path, override.content):
                continue
            try:
                base = bases.read(path)
            except SEMergeBaseUnreadable:
                self.logger.warning("Skipped the merge of %s, whose base is unreadable.", path)
                continue
            if base is None:
                self.logger.debug("No base for %s yet.", path)
                continue
            if self._normalised(base) == self._normalised(raw[path]):
                self.logger.debug("The base of %s equals the new render.", path)
                continue
            found.append(self.resolver.merge(path, base, override.content, raw[path]))
        self.logger.debug("Found %d merges.", len(found))
        return found

    def save_missing_bases(self, root: Path, folder: OverrideFolder, raw: Mapping[str, str]) -> List[str]:
        """Save the raw render as the base of each three-way override that has none.

        Args:
            root (Path): The root of the scope.
            folder (OverrideFolder): The overrides folder of the scope.
            raw (Mapping[str, str]): The raw render of the scope, by path.

        Returns:
            List[str]: The paths whose base was saved, sorted.

        Notes:
            - It writes only the bases folder.
        """
        bases = MergeBaseFolder(root)
        saved: List[str] = []
        for path in sorted(raw):
            if self._three_way(folder, path) is None:
                continue
            try:
                known = bases.read(path)
            except SEMergeBaseUnreadable:
                self.logger.warning("Kept the unreadable base of %s.", path)
                continue
            if known is not None:
                continue
            bases.save(path, raw[path])
            saved.append(path)
            self.logger.info("Saved the base of %s.", path)
        return saved

    async def upgrade(self) -> ExitCode:
        """Upgrade the managed files of every scope of the configured tools.

        Returns:
            ExitCode: The highest code of the scopes, ``SUCCESS`` when there is nothing to upgrade.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SELifecycleManifestUnreadable: When a manifest cannot be read.
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
            SELifecycleDogfoodingOff: When the project is the engine's own repository with dogfooding off.
            SEOwnClashUnmovable: When a clashing file of the team cannot be handled.
        """
        if self.scope != AiToolScope.GLOBAL:
            await self.guard.check(self.roots.project)
        config = self._load_config()
        scopes = self.lookup.scopes(config, self.scope)
        if not scopes:
            self.console.line(LineKind.INFORMATION, self.NO_TOOL)
            self.logger.info("No AI tool is configured.")
            return ExitCode.SUCCESS
        codes = [self._upgrade_scope(config, scope) for scope in scopes]
        self.logger.info("Upgraded %d scopes.", len(codes))
        return ExitCode(max(codes))
