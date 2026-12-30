from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import SEGenerationFileUnwritable, SEManifestFileUnwritable
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.module.adoption.install.backup.backup import InstallBackup
from hscaffold.module.adoption.install.exception import SEInstallWriteError


class InstallWrite:
    """The write of the managed files and ``harness.yaml`` of an installation, undone when it fails.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, at the project root.
        root (Path): The project root.
        engine_version (str): The version of the engine written in the manifest.
        backup (InstallBackup): The backups that put the replaced files back.
        manifest_file (ManifestFile): Gives the place of the manifest.
        text_file (TextFile): The writer of the configuration.
        restored (List[str]): The files put back by a failed write, empty until a failure.
        removed (List[str]): The files a failed write would have created and that are removed, empty until a failure.
        logger (Logger): The logger of the write.

    Notes:
        - **A replaced file must be in the backups given**, or a failure cannot put it back.
        - **The file of a team-owned entry is never written**, it is only listed in the manifest (BR-F2-08).
        - **No content of a file is ever logged**, only paths and counts.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(self, root: Path, engine_version: str, backup: InstallBackup, logger: Optional[Logger] = None) -> None:
        """Create the write of one installation.

        Args:
            root (Path): The project root.
            engine_version (str): The version of the engine, written in the manifest.
            backup (InstallBackup): The backups that put the replaced files back.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.engine_version = engine_version
        self.backup = backup
        self.manifest_file = ManifestFile()
        self.text_file = TextFile()
        self.restored: List[str] = []
        self.removed: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _previous_manifest(self, manifest: Path) -> Optional[bytes]:
        """Read the bytes of the manifest before anything is written.

        Args:
            manifest (Path): The manifest file.

        Returns:
            Optional[bytes]: Its bytes, or ``None`` when there is no manifest.

        Raises:
            SEInstallWriteError: If the manifest exists and cannot be read.
        """
        try:
            previous = manifest.read_bytes() if manifest.is_file() else None
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", manifest, type(error).__name__)
            raise SEInstallWriteError(
                f"Cannot read {manifest}: {type(error).__name__}, so nothing was written.",
                "Check that you may read the file, then run the command again.",
            ) from error
        self.logger.debug("Kept the manifest of before the write: %s.", previous is not None)
        return previous

    def _missing_folders(self, paths: Sequence[str]) -> Set[Path]:
        """List the folders a write of some files would create.

        Args:
            paths (Sequence[str]): The files, relative to the project root.

        Returns:
            Set[Path]: The folders below the root that do not exist.
        """
        parents = {parent for path in paths for parent in (self.root / path).parents}
        missing = {parent for parent in parents if self.root in parent.parents and not parent.exists()}
        self.logger.debug("The write may create %d folders.", len(missing))
        return missing

    def _remove(self, created: Sequence[str], folders: Set[Path]) -> List[str]:
        """Remove the files and folders that did not exist before the write.

        Args:
            created (Sequence[str]): The files that did not exist, relative to the project root.
            folders (Set[Path]): The folders that did not exist.

        Returns:
            List[str]: The files that are no longer there.
        """
        removed: List[str] = []
        for relative in created:
            target = self.root / relative
            try:
                if target.exists():
                    target.unlink()
            except OSError as error:
                self.logger.warning("Cannot remove %s: %s.", relative, type(error).__name__)
                continue
            removed.append(relative)
        for folder in sorted(folders, key=lambda item: len(item.parts), reverse=True):
            try:
                if folder.is_dir() and not any(folder.iterdir()):
                    folder.rmdir()
            except OSError as error:
                self.logger.warning("Cannot remove the folder %s: %s.", folder, type(error).__name__)
        self.logger.info("Removed %d files of the failed write.", len(removed))
        return removed

    def _restore_manifest(self, manifest: Path, previous: Optional[bytes]) -> None:
        """Put the manifest of before the write back, when there was one.

        Args:
            manifest (Path): The manifest file.
            previous (Optional[bytes]): Its bytes before the write, or ``None``.
        """
        if previous is None:
            self.logger.debug("No manifest to put back.")
            return
        try:
            self.text_file.replace(manifest, previous)
        except SETextFileUnwritable as error:
            self.logger.warning("Cannot put back %s: %s.", manifest, type(error).__name__)

    def _list_owned(self, manifest: Manifest, owned: Sequence[ManifestEntry], path: Path) -> Manifest:
        """Add the team-owned entries to a manifest and save it.

        Args:
            manifest (Manifest): The manifest of the managed files.
            owned (Sequence[ManifestEntry]): The team-owned entries.
            path (Path): The manifest file.

        Returns:
            Manifest: The manifest saved, an entry of the same path replaced, its entries sorted by path.
        """
        entries = {entry.path: entry for entry in [*manifest.files, *owned]}
        listed = manifest.model_copy(update={"files": [entries[key] for key in sorted(entries)]})
        self.manifest_file.save(listed, path)
        self.logger.debug("Listed %d team-owned entries in the manifest.", len(owned))
        return listed

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(
        self,
        files: Sequence[Tuple[ManagedFile, bytes]],
        config_text: str,
        backups: Sequence[ReportBackup],
        owned: Sequence[ManifestEntry] = (),
    ) -> Manifest:
        """Write the managed files and their manifest, then ``harness.yaml``.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The managed files and their content.
            config_text (str): The text of ``harness.yaml``, its line endings kept.
            backups (Sequence[ReportBackup]): The backups of the files the write replaces.
            owned (Sequence[ManifestEntry]): The team-owned entries to list, their files left as they are.

        Returns:
            Manifest: The manifest written.

        Raises:
            SEInstallWriteError: If a write fails, after the replaced files are put back and the new ones removed.
        """
        manifest_path = self.manifest_file.location(self.root)
        previous = self._previous_manifest(manifest_path)
        team = {entry.path for entry in owned}
        files = [(file, content) for file, content in files if file.path not in team]
        paths = [file.path for file, _ in files]
        paths += [self.CONFIG_FILE, manifest_path.relative_to(self.root).as_posix()]
        created = [path for path in paths if not (self.root / path).exists()]
        folders = self._missing_folders(paths)
        generation = Generation(self.root, AiToolScope.PROJECT, self.engine_version)
        try:
            manifest = generation.generate(files)
            if owned:
                manifest = self._list_owned(manifest, owned, manifest_path)
            self.text_file.replace(self.root / self.CONFIG_FILE, config_text.encode("utf-8"))
        except (SEGenerationFileUnwritable, SEManifestFileUnwritable, SETextFileUnwritable, OSError) as error:
            self.logger.warning("The write failed with %s, undoing it.", type(error).__name__)
            self.restored = self.backup.restore(backups)
            self.removed = self._remove([path for path in created if path not in self.restored], folders)
            self._restore_manifest(manifest_path, previous)
            lost = [backup.original for backup in backups if backup.original not in self.restored]
            self.logger.error(
                "The write failed: %d restored, %d removed, %d not restored.",
                len(self.restored),
                len(self.removed),
                len(lost),
            )
            raise SEInstallWriteError(
                f"The write failed: restored {', '.join(self.restored) or 'nothing'}; "
                f"removed {', '.join(self.removed) or 'nothing'}; "
                f"not restored {', '.join(lost) or 'nothing'}.",
                f"Fix the cause, then run the command again. The backups are in {self.backup.folder()}.",
            ) from error
        self.logger.info("Installed %d managed files and %s.", len(files), self.CONFIG_FILE)
        return manifest
