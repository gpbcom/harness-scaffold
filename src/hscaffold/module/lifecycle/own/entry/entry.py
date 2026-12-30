from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.module.lifecycle.own.exception import (
    SEOwnPathGenerated,
    SEOwnPathInvalid,
    SEOwnPathNotInToolFolder,
)


class OwnedEntry:
    """The manifest entry of a file the team owns: its path, what may be marked, its kind and the entry itself.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` with the kinds of the team's files.
        FOLDERS_KEY (ClassVar[str]): The key of the kinds by the first folder below a tool folder.
        DEFAULT_KEY (ClassVar[str]): The key of the kind of every other file.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        text_file (TextFile): The hasher of the content.
        logger (Logger): The logger of the entry.
    """

    SECTION: ClassVar[str] = "team-file-kinds"
    FOLDERS_KEY: ClassVar[str] = "folders"
    DEFAULT_KEY: ClassVar[str] = "default"

    def __init__(
        self,
        app_config: Optional[AppConfigFile] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the builder of team-owned entries.

        Args:
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            text_file (Optional[TextFile]): The hasher of the content, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.app_config = app_config if app_config else AppConfigFile()
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _below(self, path: str, folders: Sequence[str]) -> Optional[str]:
        """Give the part of a path below the first folder that holds it.

        Args:
            path (str): The normalised path.
            folders (Sequence[str]): The tool folders.

        Returns:
            Optional[str]: The part below the folder, or ``None`` when no folder holds the path.
        """
        for folder in folders:
            prefix = folder.rstrip("/") + "/"
            if path.startswith(prefix):
                self.logger.debug("%s is in the folder %s.", path, folder)
                return path[len(prefix) :]
        self.logger.debug("%s is in no tool folder.", path)
        return None

    def _generated(self, path: str, manifest: Optional[Manifest], exceptions: Sequence[str]) -> bool:
        """Tell whether the engine manages a path or never lets it be listed.

        Args:
            path (str): The normalised path.
            manifest (Optional[Manifest]): The manifest of the scope, if any.
            exceptions (Sequence[str]): The exceptions of the tool folders, a trailing ``/`` marking a whole folder.

        Returns:
            bool: ``True`` for an engine entry of the manifest or a path an exception covers.
        """
        entry = manifest.entry(path) if manifest else None
        if entry is not None and not entry.is_team_owned:
            self.logger.debug("%s is a managed file.", path)
            return True
        covered = any(path == item or (item.endswith("/") and path.startswith(item)) for item in exceptions)
        self.logger.debug("%s is covered by an exception: %s.", path, covered)
        return covered

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, path: str) -> str:
        """Turn a path into a plain relative one with ``/``, dropping one leading ``./``.

        Args:
            path (str): The path the person gave.

        Returns:
            str: The normalised path.

        Raises:
            SEOwnPathInvalid: If the path is empty, absolute, has a drive, or an empty, ``.`` or ``..`` segment.
        """
        text = path.replace("\\", "/").removeprefix("./")
        if re.match(r"[A-Za-z]:", text) or any(part in ("", ".", "..") for part in text.split("/")):
            self.logger.error("The path %r is not a plain relative one.", path)
            raise SEOwnPathInvalid(
                f"Invalid path: {path!r}.",
                "Give a path relative to the scope root, with no empty, '.' or '..' segment.",
            )
        self.logger.debug("Normalised the path to %s.", text)
        return text

    def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None:
        """Check that a path may be marked as team-owned.

        Args:
            path (str): The normalised path.
            manifest (Optional[Manifest]): The manifest of the scope, if any.
            folders (Sequence[str]): The folders of the chosen tools.
            exceptions (Sequence[str]): The exceptions of those folders.

        Raises:
            SEOwnPathGenerated: If the path is a managed file or covered by an exception.
            SEOwnPathNotInToolFolder: If no folder of the chosen tools holds the path.
        """
        if self._generated(path, manifest, exceptions):
            self.logger.error("The path %s is generated and cannot be marked.", path)
            raise SEOwnPathGenerated(
                f"The path {path} is generated or personal, so the team cannot own it.",
                "To change a managed file, write an override under .hscaffold/overrides/.",
            )
        if self._below(path, folders) is None:
            self.logger.error("The path %s is in no folder of a chosen tool.", path)
            raise SEOwnPathNotInToolFolder(
                f"The path {path} is in no folder of a chosen tool.",
                f"Give a path below one of: {', '.join(folders)}.",
            )
        self.logger.debug("%s may be marked.", path)

    def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind:
        """Give the kind of a team file, from the first folder below its tool folder.

        Args:
            path (str): The normalised path.
            folders (Sequence[str]): The folders of the chosen tools.

        Returns:
            ManagedFileKind: The kind of the folder in ``app.yaml``, else the default one.
        """
        segment = (self._below(path, folders) or "").split("/")[0]
        value = self.app_config.find(self.SECTION, self.FOLDERS_KEY, segment)
        if value is None:
            value = self.app_config.section(self.SECTION, self.DEFAULT_KEY)
        self.logger.debug("The kind of %s is %s.", path, value)
        return ManagedFileKind(str(value))

    def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry:
        """Build the team-owned entry of a file.

        Args:
            path (str): The normalised path.
            content (bytes): The bytes of the file.
            folders (Sequence[str]): The folders of the chosen tools.

        Returns:
            ManifestEntry: The entry, with the hash of the bytes.
        """
        entry = ManifestEntry(
            path=path,
            tool=ManifestEntry.TEAM_TOOL,
            kind=self.kind_of(path, folders),
            template=ManifestEntry.TEAM_TEMPLATE,
            owner=ManifestOwner.TEAM,
            hash=self.text_file.digest(content),
        )
        self.logger.info("Built the team-owned entry of %s.", path)
        return entry
