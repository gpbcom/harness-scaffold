from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.exception import SEGenerationFileUnwritable
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.override.merge.merge import ThreeWayMerge
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.merge.enums import OverlapChoice
from hscaffold.model.engine.managed.merge.merge import FileMerge
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.backup.backup import BackupFolder
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.lifecycle.upgrade.diff.diff import UpgradeDiff
from hscaffold.module.lifecycle.upgrade.merge.merge import UpgradeMerge
from hscaffold.module.lifecycle.upgrade.preview.merge import MergeScreen
from hscaffold.module.lifecycle.upgrade.preview.preview import PreviewScreen
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class Upgrade(LifecycleFlow):
    """The flow behind ``hscaffold upgrade``: preview the changes, confirm, then write.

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
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        scope (Optional[AiToolScope]): The only scope to upgrade, or ``None`` for every scope of the tools.
        dry_run (bool): Whether to show the changes and write nothing.
        assume_yes (bool): Whether to write without asking, skipping every file edited by hand.
        lookup (AdapterLookup): The adapters of the configuration.
        console (TerminalConsole): The console everything is printed and asked through.
        logger (Logger): Logger instance.

    Notes:
        - **A file edited by hand is never overwritten unless the person confirms that file**, and a backup is saved.
        - **No file content is logged**, only paths and counts.
        - A second run on the same input changes nothing.
        - **The override file under ``.hscaffold/overrides/`` is never written**, only the managed file.
        - A base is recorded only with a confirmed write.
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

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        scope: Optional[AiToolScope] = None,
        dry_run: bool = False,
        assume_yes: bool = False,
        lookup: Optional[AdapterLookup] = None,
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
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, scope, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.dry_run = dry_run
        self.assume_yes = assume_yes
        self.lookup = lookup if lookup else AdapterLookup()

    ############################
    # Internal Helpers Methods #
    ############################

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

    def _offered(
        self,
        root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        overrides: OverrideReport,
        raw: Mapping[str, str],
        manifest: Optional[Manifest],
        preview: ChangePreview,
        merger: UpgradeMerge,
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
            merger (UpgradeMerge): The merge step of the scope.

        Returns:
            Tuple[List[Tuple[ManagedFile, bytes]], List[FileMerge], ChangePreview]: The files, the merges to offer
                and the preview to show.

        Notes:
            - A merge with an overlap is always offered, since its resolution on the team's side equals the override.
        """
        drifted = {change.path for change in preview.drifted}
        resolver = ThreeWayMerge()
        offered: List[FileMerge] = []
        taken: Dict[str, bytes] = {}
        for merge in merger.merges(raw):
            if merge.path in drifted:
                self.logger.debug("Skipped the merge of %s, which was edited by hand.", merge.path)
                continue
            text = resolver.resolve(merge)
            if not merge.has_overlap and self._on_disk(root, merge.path) == text:
                taken[merge.path] = text.encode("utf-8")
            else:
                offered.append(merge)
        if not taken:
            return list(files), offered, preview
        shown = [(file, taken.get(file.path, content)) for file, content in files]
        again = UpgradeDiff(root).compare(scope, shown, overrides, manifest, self.engine_version)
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
        screen = MergeScreen(self.console)
        for hunk in merge.overlaps:
            screen.display_overlap(merge, hunk)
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
        resolver = ThreeWayMerge()
        accepted: Dict[str, str] = {}
        for merge in offered:
            question = self.MERGE_QUESTION.format(path=merge.path)
            match ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask():
                case ConfirmAnswer.YES:
                    accepted[merge.path] = resolver.resolve(merge, self._choices(merge))
                case _:
                    MergeScreen(self.console).display_unmerged(merge)
        self.logger.debug("Accepted %d of %d merges.", len(accepted), len(offered))
        return accepted

    def _team_side(self, offered: Sequence[FileMerge]) -> Tuple[Dict[str, str], bool]:
        """Take every offered merge with every overlap on the team's side.

        Args:
            offered (Sequence[FileMerge]): The merges to offer.

        Returns:
            Tuple[Dict[str, str], bool]: The resolved text of each merge by path, and whether an overlap was kept.
        """
        resolver = ThreeWayMerge()
        kept = False
        for merge in offered:
            if merge.has_overlap:
                self.console.line(LineKind.WARNING, self.OVERLAP_KEPT.format(path=merge.path))
                kept = True
        self.logger.debug("Took %d merges on the team's side.", len(offered))
        return {merge.path: resolver.resolve(merge) for merge in offered}, kept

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
        merger: UpgradeMerge,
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
            merger (UpgradeMerge): The merge step of the scope.

        Returns:
            str: The sentence that says what was written.

        Raises:
            SELifecycleBackupFailed: When a backup cannot be saved.
            SEGenerationFileUnwritable: When a file cannot be written or removed.
            SEMergeBaseUnwritable: When a merge base cannot be saved.
        """
        kinds = {change.path: change.kind for change in preview.changes}
        removed_paths = [change.path for change in preview.changes if change.kind == ChangeKind.REMOVED]
        BackupFolder(root).save(replaced, self._backup_stamp())
        removed = self._remove(root, removed_paths)
        if removed_paths and manifest is not None:
            kept = [entry for entry in manifest.files if entry.path not in set(removed_paths)]
            ManifestFile().save(manifest.model_copy(update={"files": kept}), ManifestFile().location(root))
        batch = [
            (file, merged[file.path].encode("utf-8") if file.path in merged else content)
            for file, content in files
            if kinds[file.path] in (ChangeKind.ADDED, ChangeKind.CHANGED, ChangeKind.UNCHANGED) or file.path in replaced
        ]
        Generation(root, scope, self.engine_version).generate(batch)
        merger.save_missing_bases(raw)
        written = len([file for file, _ in batch if kinds[file.path] != ChangeKind.UNCHANGED])
        skipped = len(preview.drifted) - len(replaced)
        count = len([file for file, _ in batch if file.path in merged])
        self.logger.info("Wrote %d files, removed %d, skipped %d, merged %d.", written, removed, skipped, count)
        sentence = f"Written: {written} files. Removed: {removed}. Skipped: {skipped}. Manifest updated."
        return f"{sentence} Merged: {count}." if count else sentence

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
        """
        root = self.roots.of(scope)
        manifest = self._read_manifest(root)
        renderer = ScopeRender(root, scope, self.lookup)
        files, overrides = renderer.render(config, self.scope)
        raw = renderer.render_raw(config, self.scope)
        merger = UpgradeMerge(root, OverrideFolder(root, comment_styles=renderer.packs.comment_styles(config)))
        preview = UpgradeDiff(root).compare(scope, files, overrides, manifest, self.engine_version)
        files, offered, preview = self._offered(root, scope, files, overrides, raw, manifest, preview, merger)
        PreviewScreen(self.COMMAND, self.console).display(preview)
        MergeScreen(self.console).display(offered)
        if self.dry_run or (preview.is_up_to_date and not offered):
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
            answer = ConfirmPrompt(self.console, self.WRITE_QUESTION, self.YES_OPTION, default=False).ask()
        else:
            merged, kept = self._team_side(offered)
            answer = ConfirmAnswer.YES
        match answer:
            case ConfirmAnswer.UNATTENDED:
                self.console.line(LineKind.WARNING, self.UNATTENDED)
                return ExitCode.FAILURE
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, self.DECLINED)
                return ExitCode.SUCCESS
            case ConfirmAnswer.YES:
                sentence = self._apply(root, scope, files, preview, replaced, manifest, merged, raw, merger)
                self.console.line(LineKind.DONE, sentence)
        return ExitCode.FAILURE if kept or len(preview.drifted) > len(replaced) else ExitCode.SUCCESS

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
        scopes = self.lookup.scopes(config, self.scope)
        if not scopes:
            self.console.line(LineKind.INFORMATION, self.NO_TOOL)
            self.logger.info("No AI tool is configured.")
            return ExitCode.SUCCESS
        codes = [self._upgrade_scope(config, scope) for scope in scopes]
        self.logger.info("Upgraded %d scopes.", len(codes))
        return ExitCode(max(codes))
