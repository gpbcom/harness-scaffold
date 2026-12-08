from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.managed.generations.generation import Generation
from hscaffold.managed.manifests.manifest_file import ManifestFile
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.manifests.manifest import Manifest
from hscaffold.modules.setup.atomic_writes.atomic_write import AtomicWrite
from hscaffold.modules.setup.atomic_writes.exceptions import SEAtomicWriteUnwritable
from hscaffold.modules.setup.writers.exceptions import SEStepWriterUnmanagedFile, SEStepWriterUnwritable


class StepWriter:
    """Write the files of one step into a scope, and record them in the scope's manifest.

    Attributes:
        engine_version (str): The version of the engine written in the manifest.
        atomic_write (AtomicWrite): The writer of one file through a temporary name.
        manifest_file (ManifestFile): The reader of the scope's manifest.
        logger (Logger): The logger of the writer.

    Notes:
        - **A file that exists, holds other bytes and that no manifest lists is never overwritten** (BR-F3-01).
        - A file that already holds the bytes to write is accepted, so that a killed step runs again (BR-F1-05).
        - It logs paths and counts, never content.
    """

    def __init__(self, engine_version: str, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            engine_version (str): The version of the engine, written in the manifest.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.engine_version = engine_version
        self.atomic_write = AtomicWrite()
        self.manifest_file = ManifestFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _missing_parents(self, scope_root: Path, target: Path) -> List[Path]:
        """List the folders of a target that do not exist yet, outermost first.

        Args:
            scope_root (Path): The folder the search stops at.
            target (Path): The file to write.

        Returns:
            List[Path]: The missing parent folders, outermost first.
        """
        missing: List[Path] = []
        parent = target.parent
        while parent != scope_root and parent != parent.parent and not parent.exists():
            missing.append(parent)
            parent = parent.parent
        missing.reverse()
        self.logger.debug("Found %d missing folders for %s.", len(missing), target)
        return missing

    def _rollback(self, files: Sequence[Path], folders: Sequence[Path]) -> None:
        """Remove what this call created, the folders innermost first.

        Args:
            files (Sequence[Path]): The files this call created.
            folders (Sequence[Path]): The folders this call created, outermost first.
        """
        for file in files:
            file.unlink(missing_ok=True)
            self.atomic_write.temporary_path(file).unlink(missing_ok=True)
        for folder in reversed(folders):
            try:
                folder.rmdir()
            except OSError as error:
                self.logger.warning("Cannot remove the folder %s (%s).", folder, type(error).__name__)
        self.logger.info("Removed %d files and %d folders.", len(files), len(folders))

    ############################
    # Publicly Exposed Methods #
    ############################

    def unmanaged(self, scope_root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[str]:
        """List the files of a batch that exist and that the engine does not manage.

        Args:
            scope_root (Path): The folder the paths start from.
            files (Sequence[Tuple[ManagedFile, bytes]]): The files to write, with their bytes.

        Returns:
            List[str]: The sorted paths whose target exists, is listed in no manifest and holds other bytes.
        """
        manifest = self.manifest_file.read(scope_root)
        listed: Set[str] = {entry.path for entry in manifest.files} if manifest is not None else set()
        refused: List[str] = []
        for file, content in files:
            target = scope_root / file.path
            if not target.exists() or file.path in listed:
                continue
            if target.is_file() and target.read_bytes() == content:
                continue
            refused.append(file.path)
        self.logger.debug("Found %d unmanaged files.", len(refused))
        return sorted(refused)

    def write(
        self,
        scope_root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        on_file: Optional[Callable[[str], None]] = None,
    ) -> Manifest:
        """Write the files of a step and record them in the manifest.

        Args:
            scope_root (Path): The folder the files are written in.
            scope (AiToolScope): The scope of the manifest.
            files (Sequence[Tuple[ManagedFile, bytes]]): The files to write, with their bytes.
            on_file (Optional[Callable[[str], None]]): Called with each path once it is written.

        Returns:
            Manifest: The manifest written for the batch.

        Raises:
            SEStepWriterUnmanagedFile: If a file exists, holds other bytes and is listed by no manifest.
            SEStepWriterUnwritable: If a file cannot be written, after the removal of what this call created.
        """
        refused = self.unmanaged(scope_root, files)
        if refused:
            self.logger.error("Cannot write %s, as it is not managed.", refused[0])
            raise SEStepWriterUnmanagedFile(
                f"Cannot write {refused[0]}: the file exists and hscaffold does not manage it.",
                "Move or remove the file, then run hscaffold init again.",
            )
        created_files: List[Path] = []
        created_folders: List[Path] = []
        for file, content in sorted(files, key=lambda item: item[0].path):
            target = scope_root / file.path
            existed = target.exists()
            try:
                for folder in self._missing_parents(scope_root, target):
                    folder.mkdir()
                    created_folders.append(folder)
                self.atomic_write.write(target, content)
            except (SEAtomicWriteUnwritable, OSError) as error:
                self._rollback(created_files, created_folders)
                self.logger.error("Cannot write %s (%s).", file.path, type(error).__name__)
                raise SEStepWriterUnwritable(
                    f"Cannot write {file.path}: {type(error).__name__}.",
                    "Fix the permission or free some space, then run hscaffold init again.",
                ) from error
            if not existed:
                created_files.append(target)
            if on_file is not None:
                on_file(file.path)
        manifest = Generation(scope_root, scope, self.engine_version).generate(files)
        self.logger.info("Wrote %d files.", len(files))
        return manifest
