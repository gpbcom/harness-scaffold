from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview


class UpgradeDiff:
    """Compare the render of a scope with the disk and the manifest, and build the list of changes.

    Attributes:
        NEW_FILE (ClassVar[str]): The reason of a file the manifest does not know and the disk does not hold.
        MISSING (ClassVar[str]): The reason of a managed file that is gone from the disk.
        TEMPLATE_CHANGED (ClassVar[str]): The reason of a managed file whose render changed.
        OVERRIDE_APPLIED (ClassVar[str]): The reason of a managed file whose render changed through an override.
        NO_LONGER_GENERATED (ClassVar[str]): The reason of a manifest entry that is no longer rendered.
        EDITED_BY_HAND (ClassVar[str]): The reason of a managed file edited by hand.
        NOT_MANAGED (ClassVar[str]): The reason of a file the tool never wrote.
        NO_MANAGED_FILE (ClassVar[str]): The reason of an override that targets no managed file.
        TEAM_OWNED (ClassVar[str]): The reason of a team-owned file the engine no longer renders.
        TEAM_CLASH (ClassVar[str]): The reason of a team-owned file whose path the harness now writes.
        scope_root (Path): The root of the scope.
        text_file (TextFile): The hasher of the files.
        logger (Logger): The logger of the diff.

    Notes:
        - **This class only reads**: it writes, moves and deletes nothing.
        - **A team-owned file is never removed or drifted**, it is kept.
        - **No file content is logged**, only paths and counts.
    """

    NEW_FILE: ClassVar[str] = "new managed file"
    MISSING: ClassVar[str] = "missing, written again"
    TEMPLATE_CHANGED: ClassVar[str] = "template changed"
    OVERRIDE_APPLIED: ClassVar[str] = "override applied"
    NO_LONGER_GENERATED: ClassVar[str] = "no longer generated"
    EDITED_BY_HAND: ClassVar[str] = "edited by hand, skipped"
    NOT_MANAGED: ClassVar[str] = "not a managed file, skipped"
    NO_MANAGED_FILE: ClassVar[str] = "no managed file"
    TEAM_OWNED: ClassVar[str] = "team-owned, kept"
    TEAM_CLASH: ClassVar[str] = "team-owned, the harness now writes this path"

    def __init__(self, scope_root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the diff of a scope.

        Args:
            scope_root (Path): The root of the scope.
            text_file (Optional[TextFile]): The hasher to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.scope_root = scope_root
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_edited(self, disk: Path, entry: ManifestEntry) -> bool:
        """Tell whether a file on the disk no longer has the hash of its manifest entry.

        Args:
            disk (Path): The file on the disk.
            entry (ManifestEntry): The manifest entry of the file.

        Returns:
            bool: True when the hash differs, or when the file cannot be read.
        """
        try:
            edited = self.text_file.digest_of(disk) != entry.hash
        except OSError as error:
            self.logger.warning("Cannot read %s: %s.", disk, type(error).__name__)
            return True
        self.logger.debug("Checked %s against its manifest entry.", disk)
        return edited

    def _same_bytes(self, disk: Path, content: bytes) -> bool:
        """Tell whether a file on the disk holds exactly the given bytes.

        Args:
            disk (Path): The file on the disk.
            content (bytes): The rendered content.

        Returns:
            bool: True when the disk holds a file with these bytes.
        """
        if not disk.is_file():
            return False
        try:
            return disk.read_bytes() == content
        except OSError as error:
            self.logger.warning("Cannot read %s: %s.", disk, type(error).__name__)
            return False

    def _rendered(
        self, path: str, content: bytes, overrides: OverrideReport, manifest: Optional[Manifest]
    ) -> FileChange:
        """Compare one rendered file with the disk and the manifest.

        Args:
            path (str): The path of the file relative to the scope root.
            content (bytes): The rendered content.
            overrides (OverrideReport): The report of the override merge.
            manifest (Optional[Manifest]): The manifest of the scope, if any.

        Returns:
            FileChange: The change of the file.
        """
        disk = self.scope_root / path
        entry = manifest.entry(path) if manifest else None
        self.logger.debug("Comparing %s.", path)
        if self._same_bytes(disk, content):
            return FileChange(path=path, kind=ChangeKind.UNCHANGED)
        if entry is not None and entry.is_team_owned:
            return FileChange(path=path, kind=ChangeKind.KEPT, reason=self.TEAM_CLASH)
        if entry is None:
            if not disk.exists():
                return FileChange(path=path, kind=ChangeKind.ADDED, reason=self.NEW_FILE)
            return FileChange(path=path, kind=ChangeKind.DRIFTED, reason=self.NOT_MANAGED)
        if not disk.exists():
            return FileChange(path=path, kind=ChangeKind.CHANGED, reason=self.MISSING)
        if self._is_edited(disk, entry):
            return FileChange(path=path, kind=ChangeKind.DRIFTED, reason=self.EDITED_BY_HAND)
        reason = self.OVERRIDE_APPLIED if path in overrides.applied else self.TEMPLATE_CHANGED
        return FileChange(path=path, kind=ChangeKind.CHANGED, reason=reason)

    def _dropped(self, entry: ManifestEntry) -> FileChange:
        """Compare a manifest entry that is no longer rendered with the disk.

        Args:
            entry (ManifestEntry): The manifest entry.

        Returns:
            FileChange: ``KEPT`` when the team owns the file, else ``REMOVED`` when it is gone or untouched
            and ``DRIFTED`` when edited by hand.
        """
        disk = self.scope_root / entry.path
        self.logger.debug("Comparing the dropped entry %s.", entry.path)
        if entry.is_team_owned:
            return FileChange(path=entry.path, kind=ChangeKind.KEPT, reason=self.TEAM_OWNED)
        if not disk.exists() or not self._is_edited(disk, entry):
            return FileChange(path=entry.path, kind=ChangeKind.REMOVED, reason=self.NO_LONGER_GENERATED)
        return FileChange(path=entry.path, kind=ChangeKind.DRIFTED, reason=self.EDITED_BY_HAND)

    ############################
    # Publicly Exposed Methods #
    ############################

    def compare(
        self,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        overrides: OverrideReport,
        manifest: Optional[Manifest],
        engine_to: str,
    ) -> ChangePreview:
        """Build the preview of the changes an upgrade would make.

        Args:
            scope (AiToolScope): The scope.
            files (Sequence[Tuple[ManagedFile, bytes]]): Each rendered file with its final content.
            overrides (OverrideReport): The report of the override merge.
            manifest (Optional[Manifest]): The manifest of the scope, ``None`` before the first generation.
            engine_to (str): The engine version now.

        Returns:
            ChangePreview: The changes, sorted by path, with the engines and the overrides kept.
        """
        changes: Dict[str, FileChange] = {}
        for file, content in files:
            changes[file.path] = self._rendered(file.path, content, overrides, manifest)
        for entry in manifest.files if manifest else []:
            if entry.path not in changes:
                changes[entry.path] = self._dropped(entry)
        orphans: List[FileChange] = []
        for target in overrides.orphans:
            path = f"{OverrideFolder.DEFAULT_FOLDER}/{target}"
            orphans.append(FileChange(path=path, kind=ChangeKind.ORPHAN, reason=self.NO_MANAGED_FILE))
        preview = ChangePreview(
            scope=scope,
            manifest=f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}",
            engine_from=manifest.engine_version if manifest else None,
            engine_to=engine_to,
            changes=[*changes.values(), *orphans],
            overrides_kept=len(overrides.applied),
        )
        self.logger.info("Compared %d rendered files with the scope.", len(files))
        return preview
