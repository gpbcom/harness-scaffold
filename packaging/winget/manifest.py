from __future__ import annotations

# Standard library imports
import hashlib
import json
import logging
import os
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.core.packaging.winget.file.file import WingetFile


class WingetManifest:
    """The winget manifest files of the Windows release archive.

    Attributes:
        IDENTIFIER (str): Winget package identifier.
        PUBLISHER (str): Publisher shown by winget.
        PACKAGE_NAME (str): Package name shown by winget.
        PACKAGE_URL (str): Home page of the package.
        LICENSE (str): Licence of the package.
        SHORT_DESCRIPTION (str): One-line description of the package.
        MONIKER (str): Short name to install the package by.
        PROGRAM (str): Programme inside the archive.
        LOCALE (str): Default locale of the manifest.
        MANIFEST_VERSION (str): Version of the winget manifest schema.
        ARCHIVE_PATTERN (str): Pattern of the archive name, with its ``version`` group.
        OUTPUT_FOLDER (str): Default folder the manifests are written to.
        archive (Path): The release archive.
        base_url (str): Address of the folder that serves the archive.
        version (Optional[str]): Version given by the caller, or ``None``.
        logger (Logger): Logger of the manifest.

    Notes:
        - The identifier ``Gpbcom.HarnessScaffold`` is Proposed with ticket T9.04.
        - The archive is a zip whose one top folder is its name without ``.zip``, holding ``hscaffold.exe`` and its
          ``lib/``, so the installer is a ``zip`` with a nested ``portable`` file.
        - Winget checks the hash at install, so an archive with one byte changed is refused.
        - This file runs with the project (``uv run --locked --no-dev python packaging/winget/manifest.py``), and is
          never imported as a package.
        - The pipeline step that runs it on each release is T9.07's.
    """

    IDENTIFIER: ClassVar[str] = "Gpbcom.HarnessScaffold"
    PUBLISHER: ClassVar[str] = "gpbcom"
    PACKAGE_NAME: ClassVar[str] = "Harness-Scaffold"
    PACKAGE_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold"
    LICENSE: ClassVar[str] = "Apache-2.0"
    SHORT_DESCRIPTION: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    MONIKER: ClassVar[str] = "hscaffold"
    PROGRAM: ClassVar[str] = "hscaffold.exe"
    LOCALE: ClassVar[str] = "en-US"
    MANIFEST_VERSION: ClassVar[str] = "1.6.0"
    ARCHIVE_PATTERN: ClassVar[str] = r"^hscaffold-(?P<version>.+)-windows-x86_64\.zip$"
    OUTPUT_FOLDER: ClassVar[str] = "build/winget"

    def __init__(
        self,
        archive: Path,
        base_url: str,
        version: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the manifest generator.

        Args:
            archive (Path): The release archive.
            base_url (str): Address of the folder that serves the archive.
            version (Optional[str]): Package version, read from the archive name when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.archive = archive
        self.base_url = base_url
        self.version = version
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _quote(self, value: str) -> str:
        """Write a string as a double-quoted YAML scalar.

        Args:
            value (str): The string to write.

        Returns:
            str: The quoted scalar, so that a version such as ``1.0`` stays a string.
        """
        return json.dumps(value)

    def _schema(self, kind: str) -> str:
        """Write the schema comment that opens a manifest file.

        Args:
            kind (str): Manifest type: ``version``, ``installer`` or ``defaultLocale``.

        Returns:
            str: The comment line, with its newline.
        """
        return f"# yaml-language-server: $schema=https://aka.ms/winget-manifest.{kind}.{self.MANIFEST_VERSION}.schema.json\n"

    def _version_text(self, version: str) -> str:
        """Write the text of the version manifest.

        Args:
            version (str): Package version.

        Returns:
            str: The YAML text.
        """
        return (
            self._schema("version")
            + f"PackageIdentifier: {self._quote(self.IDENTIFIER)}\n"
            + f"PackageVersion: {self._quote(version)}\n"
            + f"DefaultLocale: {self._quote(self.LOCALE)}\n"
            + f"ManifestType: {self._quote('version')}\n"
            + f"ManifestVersion: {self._quote(self.MANIFEST_VERSION)}\n"
        )

    def _installer_text(self, version: str, url: str, digest: str) -> str:
        """Write the text of the installer manifest.

        Args:
            version (str): Package version.
            url (str): Address of the archive.
            digest (str): Upper-case SHA-256 of the archive.

        Returns:
            str: The YAML text.
        """
        stem = self.archive.name[: -len(".zip")] if self.archive.name.endswith(".zip") else self.archive.name
        relative = f"{stem}\\{self.PROGRAM}"
        return (
            self._schema("installer")
            + f"PackageIdentifier: {self._quote(self.IDENTIFIER)}\n"
            + f"PackageVersion: {self._quote(version)}\n"
            + f"InstallerType: {self._quote('zip')}\n"
            + f"NestedInstallerType: {self._quote('portable')}\n"
            + "ArchiveBinariesDependOnPath: true\n"
            + "NestedInstallerFiles:\n"
            + f"  - RelativeFilePath: {self._quote(relative)}\n"
            + f"    PortableCommandAlias: {self._quote(self.MONIKER)}\n"
            + "Commands:\n"
            + f"  - {self._quote(self.MONIKER)}\n"
            + "Installers:\n"
            + f"  - Architecture: {self._quote('x64')}\n"
            + f"    InstallerUrl: {self._quote(url)}\n"
            + f"    InstallerSha256: {self._quote(digest)}\n"
            + f"ManifestType: {self._quote('installer')}\n"
            + f"ManifestVersion: {self._quote(self.MANIFEST_VERSION)}\n"
        )

    def _locale_text(self, version: str) -> str:
        """Write the text of the default locale manifest.

        Args:
            version (str): Package version.

        Returns:
            str: The YAML text.
        """
        return (
            self._schema("defaultLocale")
            + f"PackageIdentifier: {self._quote(self.IDENTIFIER)}\n"
            + f"PackageVersion: {self._quote(version)}\n"
            + f"PackageLocale: {self._quote(self.LOCALE)}\n"
            + f"Publisher: {self._quote(self.PUBLISHER)}\n"
            + f"PackageName: {self._quote(self.PACKAGE_NAME)}\n"
            + f"PackageUrl: {self._quote(self.PACKAGE_URL)}\n"
            + f"License: {self._quote(self.LICENSE)}\n"
            + f"ShortDescription: {self._quote(self.SHORT_DESCRIPTION)}\n"
            + f"Moniker: {self._quote(self.MONIKER)}\n"
            + f"ManifestType: {self._quote('defaultLocale')}\n"
            + f"ManifestVersion: {self._quote(self.MANIFEST_VERSION)}\n"
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def package_version(self) -> str:
        """Give the version of the package.

        Returns:
            str: The version given to the constructor, or the one read from the archive name.

        Raises:
            ValueError: When no version is given and the archive name does not match ``ARCHIVE_PATTERN``.
        """
        if self.version:
            return self.version
        found = re.match(self.ARCHIVE_PATTERN, self.archive.name)
        if found is None:
            self.logger.error("The archive name %s holds no version.", self.archive.name)
            raise ValueError(
                f"Invalid archive name: {self.archive.name!r}. "  # noqa: E501
                "It must look like hscaffold-<version>-windows-x86_64.zip."
            )
        self.logger.debug("Read version %s from %s.", found.group("version"), self.archive.name)
        return found.group("version")

    def url(self) -> str:
        """Give the address the archive is downloaded from.

        Returns:
            str: The base address and the archive name, joined by one slash.

        Raises:
            ValueError: When the base address starts with neither ``http://`` nor ``https://``.
        """
        if not self.base_url.startswith(("http://", "https://")):
            self.logger.error("The base address %r is not an HTTP address.", self.base_url)
            raise ValueError(
                f"Invalid base address: {self.base_url!r}. "  # noqa: E501
                "It must start with http:// or https://."
            )
        return self.base_url.rstrip("/") + "/" + self.archive.name

    def sha256(self) -> str:
        """Compute the hash of the archive.

        Returns:
            str: The upper-case hexadecimal SHA-256 of the archive's bytes.

        Raises:
            FileNotFoundError: When the archive is missing.
        """
        if not self.archive.is_file():
            self.logger.error("The archive %s is missing.", self.archive)
            raise FileNotFoundError(f"The archive {self.archive} is missing.")
        digest = hashlib.sha256()
        with open(self.archive, "rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest().upper()

    def files(self) -> List[WingetFile]:
        """Write the text of each manifest file.

        Returns:
            List[WingetFile]: The version, installer and default locale manifests, in that order.

        Raises:
            ValueError: When the version or the base address is invalid.
            FileNotFoundError: When the archive is missing.
        """
        version = self.package_version()
        url = self.url()
        digest = self.sha256()
        return [
            WingetFile(name=f"{self.IDENTIFIER}.yaml", text=self._version_text(version)),
            WingetFile(name=f"{self.IDENTIFIER}.installer.yaml", text=self._installer_text(version, url, digest)),
            WingetFile(name=f"{self.IDENTIFIER}.locale.{self.LOCALE}.yaml", text=self._locale_text(version)),
        ]

    def write(self, folder: Path) -> List[Path]:
        """Write the manifest files to a folder.

        Args:
            folder (Path): Folder to write to, created with its parents.

        Returns:
            List[Path]: The sorted paths written.

        Raises:
            ValueError: When the version or the base address is invalid.
            FileNotFoundError: When the archive is missing.
        """
        files = self.files()
        folder.mkdir(parents=True, exist_ok=True)
        written: List[Path] = []
        for file in files:
            path = folder / file.name
            with open(path, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(file.text)
            written.append(path)
        written.sort()
        self.logger.info("Wrote %d manifest files to %s.", len(written), folder)
        return written

    @staticmethod
    def main() -> int:
        """Write the manifests of the archive named by the environment.

        Returns:
            int: 0 when the manifests are written, 2 when the inputs are refused.

        Notes:
            - The logs go to the standard error, so the standard output holds one sentence.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        base_url = os.environ.get("HSCAFFOLD_ARCHIVE_BASE_URL", "")
        if not base_url:
            sys.stdout.write("HSCAFFOLD_ARCHIVE_BASE_URL is not set.\n")
            return 2
        source = Path(os.environ.get("HSCAFFOLD_ARCHIVE_FOLDER") or "build/archive")
        archives = sorted(source.glob("*.zip")) if source.is_dir() else []
        if len(archives) != 1:
            sys.stdout.write(f"The folder {source} must hold exactly one zip archive.\n")
            return 2
        target = Path(os.environ.get("HSCAFFOLD_WINGET_FOLDER") or WingetManifest.OUTPUT_FOLDER)
        manifest = WingetManifest(archives[0], base_url, os.environ.get("HSCAFFOLD_RELEASE_VERSION") or None)
        try:
            manifest.write(target)
            version = manifest.package_version()
        except (ValueError, FileNotFoundError) as error:
            sys.stdout.write(f"The manifests are not written: {error}\n")
            return 2
        sys.stdout.write(f"Wrote the winget manifests of version {version} to {target}.\n")
        output_path = os.environ.get("GITHUB_OUTPUT")
        if output_path:
            with open(output_path, "a", encoding="utf-8") as output:
                output.write(f"version={version}\n")
        manifest.logger.info("Wrote the manifests for version %s.", version)
        return 0


if __name__ == "__main__":
    sys.exit(WingetManifest.main())
