from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import (
    SEGenerationFileUnwritable,
    SESettingsFileError,
    SESettingsFileUnreadable,
)
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.settings.part.part import SettingsPart


class Generation:
    """One generation of managed files in one scope, written with its manifest so that it can run again.

    Attributes:
        ROOT (str): The ``root`` written in the manifest, the scope root itself.
        scope_root (Path): The folder the scope's files are written in.
        scope (AiToolScope): The scope of the generation.
        engine_version (str): The version of the engine written in the manifest.
        manifest_file (ManifestFile): The reader and writer of the manifest.
        text_file (TextFile): The hasher of the content of a file.
        scan (SafetyScan): The scan of the skills and hooks of a batch, with its questions, before it is written.
        key_files (KeyManagedFile): The catalogue and the merge of the files managed key by key.
        mcp_check (McpServerCheck): The review of the MCP servers of a batch, before it is written.
        logger (Logger): The logger of the generation.

    Notes:
        - **No skill or hook is written without a scan**: it runs on every batch, and a file it leaves
          out is neither written nor listed in the manifest.
        - **No MCP server is written without a review**: it runs after the scan, a file it leaves out is neither
          written nor listed, and a literal credential refuses the whole batch.
        - **A key-managed file is merged key by key, never replaced**: its entry lists the keys of the harness's
          part and holds the digest of that part, not of the file.
        - Every key-managed render and file on disk is parsed before anything is written.
        - **No content of a file is ever logged**, only paths and counts.
        - A file that is not in the batch is never read, rewritten or removed, the manifest file aside.
        - **A team-owned path is never written**, even when it is in the batch, and its entry is kept as it is.
    """

    ROOT: ClassVar[str] = "."

    def __init__(
        self,
        scope_root: Path,
        scope: AiToolScope,
        engine_version: str,
        scan: Optional[SafetyScan] = None,
        key_files: Optional[KeyManagedFile] = None,
        mcp_check: Optional[McpServerCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create a generation.

        Args:
            scope_root (Path): The folder the files are written in.
            scope (AiToolScope): The scope of the generation.
            engine_version (str): The version of the engine, written in the manifest.
            scan (Optional[SafetyScan]): The safety scan of a batch, a default one when None.
            key_files (Optional[KeyManagedFile]): The files managed key by key, a default one when None.
            mcp_check (Optional[McpServerCheck]): The review of the MCP servers, a default one when None.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.scope_root = scope_root
        self.scope = scope
        self.engine_version = engine_version
        self.manifest_file = ManifestFile()
        self.text_file = TextFile()
        self.scan = scan if scan else SafetyScan()
        self.key_files = key_files if key_files else KeyManagedFile()
        self.mcp_check = mcp_check if mcp_check else McpServerCheck()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parts(self, batch: Sequence[Tuple[ManagedFile, bytes]]) -> Dict[str, SettingsPart]:
        """Parse the key-managed renders of a batch and check that their files on disk can be read.

        Args:
            batch (Sequence[Tuple[ManagedFile, bytes]]): The files and their content.

        Returns:
            Dict[str, SettingsPart]: The harness's part of each key-managed file, by path.

        Raises:
            SESettingsFileError: If a render or a file on disk of a key-managed path cannot be read or parsed.
        """
        parts: Dict[str, SettingsPart] = {}
        for file, content in batch:
            if self.key_files.spec(file.path) is None:
                continue
            parts[file.path] = self.key_files.part(file.path, content)
            target = self.scope_root / file.path
            if not target.exists():
                continue
            try:
                text = self.text_file.read(target)
            except SETextFileUnreadable as error:
                self.logger.error("Cannot read %s: %s.", target, type(error).__name__)
                raise SESettingsFileUnreadable(
                    f"Cannot read {target}.",
                    "Check that it is a file in UTF-8 that you may read.",
                ) from error
            self.key_files.handler(file.path).parse(file.path, text)
        self.logger.debug("%d of %d files are managed key by key.", len(parts), len(batch))
        return parts

    def _entry(self, file: ManagedFile, content: bytes, part: Optional[SettingsPart]) -> ManifestEntry:
        """Build the manifest entry of one file.

        Args:
            file (ManagedFile): The file.
            content (bytes): Its content.
            part (Optional[SettingsPart]): The harness's part of a key-managed file, None for a file managed whole.

        Returns:
            ManifestEntry: The entry, with the hash of the content and no keys, or the keys, possibly none, and the
                digest of the part.
        """
        return ManifestEntry(
            path=file.path,
            tool=file.tool,
            kind=file.kind,
            template=file.template,
            override=file.override,
            keys=None if part is None else self.key_files.keys(part),
            hash=self.text_file.digest(content) if part is None else self.key_files.digest(part),
        )

    def _engine_batch(
        self, current: Optional[Manifest], files: Sequence[Tuple[ManagedFile, bytes]]
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Leave the team-owned paths out of a batch.

        Args:
            current (Optional[Manifest]): The manifest on disk, if any.
            files (Sequence[Tuple[ManagedFile, bytes]]): The files of the batch and their content.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The files whose path the manifest does not list as the team's.
        """
        batch: List[Tuple[ManagedFile, bytes]] = []
        for file, content in files:
            if current and current.is_team_owned(file.path):
                self.logger.warning("Left the team-owned file %s untouched.", file.path)
                continue
            batch.append((file, content))
        self.logger.debug("%d of %d files are the engine's to write.", len(batch), len(files))
        return batch

    def _manifest(self, entries: Sequence[ManifestEntry]) -> Manifest:
        """Build and validate a manifest of this generation.

        Args:
            entries (Sequence[ManifestEntry]): The entries, in any order.

        Returns:
            Manifest: The validated manifest, its entries sorted by path.
        """
        self.logger.debug("Validating a manifest of %d entries.", len(entries))
        ordered = sorted(entries, key=lambda entry: entry.path)
        files: List[JsonValue] = [entry.model_dump(mode="json", by_alias=True, exclude_none=True) for entry in ordered]
        data: Dict[str, JsonValue] = {
            "manifest-version": Manifest.CURRENT_VERSION,
            "engine-version": self.engine_version,
            "scope": self.scope.value,
            "root": self.ROOT,
            "files": files,
        }
        return Manifest.model_validate(data)

    def _merge(self, current: Optional[Manifest], fresh: Sequence[ManifestEntry]) -> List[ManifestEntry]:
        """Merge the new entries into the current ones.

        Args:
            current (Optional[Manifest]): The manifest on disk, if any.
            fresh (Sequence[ManifestEntry]): The entries of the batch.

        Returns:
            List[ManifestEntry]: The current entries, those of the batch replacing the same paths, then the batch.
        """
        paths = {entry.path for entry in fresh}
        kept = [entry for entry in current.files if entry.path not in paths] if current else []
        self.logger.debug("Merging %d entries into %d kept.", len(fresh), len(kept))
        return kept + list(fresh)

    def _missing_folders(self, folder: Path) -> List[Path]:
        """List the folders that do not exist yet on the way to a folder.

        Args:
            folder (Path): The folder that must exist.

        Returns:
            List[Path]: The missing folders, the outermost first.
        """
        missing: List[Path] = []
        current = folder
        while not current.exists():
            missing.append(current)
            current = current.parent
        missing.reverse()
        self.logger.debug("%d folders to create for %s.", len(missing), folder)
        return missing

    def _remove_created(self, created_files: Sequence[Path], created_folders: Sequence[Path]) -> None:
        """Remove what a failed generation created.

        Args:
            created_files (Sequence[Path]): The files this call created.
            created_folders (Sequence[Path]): The folders this call created, the outermost first.
        """
        for path in created_files:
            try:
                path.unlink()
            except OSError as error:
                self.logger.warning("Cannot remove %s: %s.", path, type(error).__name__)
        for folder in reversed(created_folders):
            try:
                folder.rmdir()
            except OSError as error:
                self.logger.warning("Cannot remove the folder %s: %s.", folder, type(error).__name__)

    def _write_all(
        self,
        batch: Sequence[Tuple[ManagedFile, bytes]],
        parts: Dict[str, SettingsPart],
        created_files: List[Path],
        created_folders: List[Path],
        on_disk: List[ManifestEntry],
    ) -> None:
        """Write the files of the batch in path order, merging the key-managed ones.

        Args:
            batch (Sequence[Tuple[ManagedFile, bytes]]): The files and their content.
            parts (Dict[str, SettingsPart]): The harness's part of each key-managed file, by path.
            created_files (List[Path]): Filled with the files this call creates.
            created_folders (List[Path]): Filled with the folders this call creates.
            on_disk (List[ManifestEntry]): Filled with the entries of the files that remain with their content.
        """
        for file, content in sorted(batch, key=lambda item: item[0].path):
            target = self.scope_root / file.path
            part = parts.get(file.path)
            if part is None and target.is_file() and target.read_bytes() == content:
                self.logger.info("Left %s unchanged.", target)
                on_disk.append(self._entry(file, content, part))
                continue
            existed = target.exists()
            for folder in self._missing_folders(target.parent):
                folder.mkdir()
                created_folders.append(folder)
            written = True
            if part is None:
                target.write_bytes(content)
            else:
                written = self.key_files.write(self.scope_root, part)
            if not existed:
                created_files.append(target)
            on_disk.append(self._entry(file, content, part))
            self.logger.info("Wrote %s." if written else "Left %s unchanged.", target)

    def _recover(
        self,
        current: Optional[Manifest],
        on_disk: Sequence[ManifestEntry],
        created_files: Sequence[Path],
        created_folders: Sequence[Path],
    ) -> None:
        """Clean up after a failure and save a manifest that matches the disk.

        Args:
            current (Optional[Manifest]): The manifest before the call.
            on_disk (Sequence[ManifestEntry]): The entries of the batch's files that remain with their content.
            created_files (Sequence[Path]): The files this call created.
            created_folders (Sequence[Path]): The folders this call created.
        """
        self.logger.warning("Removing %d files created by the failed generation.", len(created_files))
        self._remove_created(created_files, created_folders)
        created = {path.relative_to(self.scope_root).as_posix() for path in created_files}
        kept = [entry for entry in on_disk if entry.path not in created]
        entries = self._merge(current, kept)
        if current is None and not entries:
            self.logger.debug("No manifest to save after the failure.")
            return
        self.manifest_file.save(self._manifest(entries), self.manifest_file.location(self.scope_root))

    ############################
    # Publicly Exposed Methods #
    ############################

    def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest:
        """Write a batch of files into the scope, then its manifest.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The files and their content, written as they are,
                but for the key-managed ones, which are merged key by key with the file on disk.

        Returns:
            Manifest: The manifest written.

        Raises:
            SEGenerationFileUnwritable: If a folder or a file cannot be written.
            SESettingsFileError: If a key-managed render or file on disk cannot be read or parsed.
            SEMcpServerCredentialRefused: If an MCP server holds a literal credential.
            SEMcpServerFileUnparsable: If the MCP servers of a file of the batch cannot be read.
            SETerminalNonInteractiveError: If the input ends before the person answers a review.

        Notes:
            - Reading the manifest or validating the batch raises before anything is written.
            - A second run of the same input changes no file and not the manifest.
            - A file of the batch whose path is team-owned is skipped with a warning, never refused.
        """
        self.logger.debug("Generating %d files in %s.", len(files), self.scope_root)
        current = self.manifest_file.read(self.scope_root)
        owned = self._engine_batch(current, files)
        parts = self._parts(owned)
        fresh = [self._entry(file, content, parts.get(file.path)) for file, content in owned]
        manifest = self._manifest(self._merge(current, fresh))
        batch = self.mcp_check.review(self.scope_root, self.scan.review(owned))
        if len(batch) != len(owned):
            self.logger.info("Left %d of %d files out of the write.", len(owned) - len(batch), len(owned))
            fresh = [self._entry(file, content, parts.get(file.path)) for file, content in batch]
            manifest = self._manifest(self._merge(current, fresh))
        created_files: List[Path] = []
        created_folders: List[Path] = []
        on_disk: List[ManifestEntry] = []
        try:
            self._write_all(batch, parts, created_files, created_folders, on_disk)
        except (OSError, SESettingsFileError) as error:
            self.logger.error("Cannot write the files in %s: %s.", self.scope_root, type(error).__name__)
            self._recover(current, on_disk, created_files, created_folders)
            raise SEGenerationFileUnwritable(
                f"Cannot write the files in {self.scope_root}.",
                "Check that the folders can be created and that you may write to them.",
            ) from error
        self.manifest_file.save(manifest, self.manifest_file.location(self.scope_root))
        self.logger.info("Generated %d files in %s.", len(batch), self.scope_root)
        return manifest
