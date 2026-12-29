from __future__ import annotations

# Standard library imports
import json
import re
import tarfile
import zipfile
import zlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.module.board.release.artefact.exception import (
    SEArtefactMetadataUnreadableError,
    SEArtefactVersionMismatchError,
)


class ArtefactVersionCheck:
    """The check that every built file gives the version of its release (REQ-T02-07).

    Attributes:
        VERSION_PATTERN (ClassVar[str]): A version written ``x.y.z`` in a file name.
        WHEEL_SUFFIX (ClassVar[str]): The end of the name of a Python wheel.
        SDIST_SUFFIX (ClassVar[str]): The end of the name of a Python source distribution.
        NPM_SUFFIX (ClassVar[str]): The end of the name of an npm package.
        WHEEL_METADATA_PATTERN (ClassVar[str]): The name of the metadata file in a wheel.
        SDIST_METADATA_PATTERN (ClassVar[str]): The name of the metadata file in a source distribution.
        NPM_MANIFEST (ClassVar[str]): The name of the manifest in an npm package.
        logger (Logger): The logger of the check.

    Notes:
        - Metadata is read from the archive in memory, so nothing is extracted to disk.
    """

    VERSION_PATTERN: ClassVar[str] = r"(?<![0-9.])[0-9]+\.[0-9]+\.[0-9]+(?![0-9]|\.[0-9])"
    WHEEL_SUFFIX: ClassVar[str] = ".whl"
    SDIST_SUFFIX: ClassVar[str] = ".tar.gz"
    NPM_SUFFIX: ClassVar[str] = ".tgz"
    WHEEL_METADATA_PATTERN: ClassVar[str] = r"[^/]+\.dist-info/METADATA"
    SDIST_METADATA_PATTERN: ClassVar[str] = r"(?:\./)?[^/]+/PKG-INFO"
    NPM_MANIFEST: ClassVar[str] = "package/package.json"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the version check.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _header_version(self, text: str) -> Optional[str]:
        """Read the ``Version:`` header of Python package metadata.

        Args:
            text (str): The metadata.

        Returns:
            Optional[str]: The version, ``None`` when the headers give none.

        Notes:
            - The headers end at the first empty line, so the description is never read.
        """
        for line in text.splitlines():
            if not line:
                break
            if line.startswith("Version:"):
                return line.removeprefix("Version:").strip() or None
        self.logger.debug("The metadata headers give no version.")
        return None

    def _wheel_version(self, file: Path) -> Optional[str]:
        """Read the version of a wheel.

        Args:
            file (Path): The wheel.

        Returns:
            Optional[str]: The version, ``None`` when the wheel gives none.

        Raises:
            zipfile.BadZipFile: If the file is no zip archive.
        """
        with zipfile.ZipFile(file) as archive:
            for name in archive.namelist():
                if re.fullmatch(self.WHEEL_METADATA_PATTERN, name):
                    return self._header_version(archive.read(name).decode("utf-8"))
        self.logger.debug("The wheel %s holds no metadata file.", file)
        return None

    def _member_text(self, archive: tarfile.TarFile, name: str) -> str:
        """Read one member of a tar archive in memory.

        Args:
            archive (tarfile.TarFile): The open archive.
            name (str): The name of the member.

        Returns:
            str: The text of the member.

        Raises:
            KeyError: If the archive has no such member, or the member is no file.
        """
        stream = archive.extractfile(name)
        if stream is None:
            self.logger.error("The archive member %s is no file.", name)
            raise KeyError(name)
        with stream:
            self.logger.debug("Reading the archive member %s.", name)
            return stream.read().decode("utf-8")

    def _sdist_version(self, file: Path) -> Optional[str]:
        """Read the version of a source distribution.

        Args:
            file (Path): The source distribution.

        Returns:
            Optional[str]: The version, ``None`` when the archive holds no ``PKG-INFO``.

        Raises:
            SEArtefactMetadataUnreadableError: If its ``PKG-INFO`` holds no version.
        """
        with tarfile.open(file, "r:gz", encoding="utf-8") as archive:
            names = [name for name in archive.getnames() if re.fullmatch(self.SDIST_METADATA_PATTERN, name)]
            if not names:
                self.logger.debug("The archive %s holds no package information.", file)
                return None
            version = self._header_version(self._member_text(archive, names[0]))
        if version is None:
            self.logger.error("The package information of %s holds no version.", file)
            raise SEArtefactMetadataUnreadableError(
                f"The package information of {file.name} holds no version.",
                "Build the package again.",
            )
        return version

    def _npm_version(self, file: Path) -> Optional[str]:
        """Read the version of an npm package.

        Args:
            file (Path): The npm package.

        Returns:
            Optional[str]: The version, ``None`` when the manifest gives none.

        Raises:
            KeyError: If the archive holds no manifest.
        """
        with tarfile.open(file, "r:gz", encoding="utf-8") as archive:
            manifest = json.loads(self._member_text(archive, self.NPM_MANIFEST))
        version = manifest.get("version") if isinstance(manifest, dict) else None
        self.logger.debug("Read the manifest of %s.", file)
        return version.strip() or None if isinstance(version, str) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def name_versions(self, name: str) -> List[str]:
        """List the versions written in a file name.

        Args:
            name (str): The file name.

        Returns:
            List[str]: Every version, in order.
        """
        return re.findall(self.VERSION_PATTERN, name)

    def metadata_version(self, file: Path) -> Optional[str]:
        """Read the version that the metadata of a package file gives.

        Args:
            file (Path): The built file.

        Returns:
            Optional[str]: The version, ``None`` for another file or a source distribution without ``PKG-INFO``.

        Raises:
            SEArtefactMetadataUnreadableError: If a package file is no readable archive, or gives no version.
        """
        try:
            if file.name.endswith(self.SDIST_SUFFIX):
                return self._sdist_version(file)
            if file.name.endswith(self.WHEEL_SUFFIX):
                version = self._wheel_version(file)
            elif file.name.endswith(self.NPM_SUFFIX):
                version = self._npm_version(file)
            else:
                self.logger.debug("The file %s has no package metadata.", file)
                return None
        except (
            zipfile.BadZipFile,
            tarfile.TarError,
            zlib.error,
            EOFError,
            KeyError,
            UnicodeDecodeError,
            json.JSONDecodeError,
            OSError,
        ) as error:
            self.logger.error("The metadata of %s cannot be read: %s.", file, type(error).__name__)
            raise SEArtefactMetadataUnreadableError(
                f"The metadata of {file.name} cannot be read.",
                "Build the package again.",
            ) from error
        if version is None:
            self.logger.error("The metadata of %s holds no version.", file)
            raise SEArtefactMetadataUnreadableError(
                f"The metadata of {file.name} holds no version.",
                "Build the package again.",
            )
        return version

    def check(self, files: Sequence[Path], version: str) -> None:
        """Refuse a built file that gives another version than the release's.

        Args:
            files (Sequence[Path]): The built files.
            version (str): The version of the release.

        Raises:
            SEArtefactVersionMismatchError: If the name or metadata of a file gives another version.
            SEArtefactMetadataUnreadableError: If the metadata of a package file cannot be read.
        """
        for file in files:
            found = self.name_versions(file.name)
            metadata = self.metadata_version(file)
            if metadata is not None:
                found.append(metadata)
            other = next((value for value in found if value != version), None)
            if other is not None:
                self.logger.error("The file %s gives the version %s, not %s.", file, other, version)
                raise SEArtefactVersionMismatchError(
                    f"The file {file.name} gives the version {other}, not {version}.",
                    "Write the release's version into the manifests and build the artefacts again.",
                )
        self.logger.info("Checked the version %s of %d built files.", version, len(files))
