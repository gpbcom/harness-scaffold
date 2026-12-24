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
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.packaging.scoop.document.document import ScoopDocument


class ScoopManifest:
    """Scoop bucket manifest of the Windows release archive.

    Attributes:
        MANIFEST_NAME (str): Name of the manifest, which makes the command ``scoop install hscaffold``.
        PROGRAM (str): Name of the program inside the archive.
        DESCRIPTION (str): Description written in the manifest.
        HOMEPAGE (str): Home page written in the manifest.
        LICENSE (str): Licence written in the manifest.
        ARCHIVE_PATTERN (str): Pattern of the archive's name, with the version as its ``version`` group.
        OUTPUT_FOLDER (str): Folder of the bucket written by default.
        CHUNK_BYTES (int): Size, in bytes, of each chunk read to hash the archive.
        archive (Path): Windows release archive.
        base_url (str): Address of the folder that serves the archive.
        version (Optional[str]): Version given, ``None`` to read it from the archive's name.
        logger (Logger): Logger of the manifest.

    Notes:
        - This file runs with the project (``uv run --locked --no-dev python packaging/scoop/manifest.py``), and is
          never imported as a package.
        - Only the 64-bit (x86-64) Windows archive exists.
        - **The name of the bucket is Proposed with this ticket**: it is not settled by the specifications.
        - The ``autoupdate`` block and the pipeline step that runs this on each release belong to T9.07.
    """

    MANIFEST_NAME: ClassVar[str] = "hscaffold.json"
    PROGRAM: ClassVar[str] = "hscaffold.exe"
    DESCRIPTION: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    HOMEPAGE: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold"
    LICENSE: ClassVar[str] = "Apache-2.0"
    ARCHIVE_PATTERN: ClassVar[str] = r"^hscaffold-(?P<version>.+)-windows-x86_64\.zip$"
    OUTPUT_FOLDER: ClassVar[str] = "build/scoop/bucket"
    CHUNK_BYTES: ClassVar[int] = 1024 * 1024

    def __init__(
        self,
        archive: Path,
        base_url: str,
        version: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the manifest.

        Args:
            archive (Path): Windows release archive.
            base_url (str): Address of the folder that serves the archive.
            version (Optional[str]): Version, read from the archive's name when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.archive = archive
        self.base_url = base_url
        self.version = version
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def package_version(self) -> str:
        """Give the version of the release.

        Returns:
            str: The version given, or the one in the archive's name.

        Raises:
            ValueError: When no version is given and the archive's name holds none.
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
        """Build the address of the archive.

        Returns:
            str: The base address and the archive's name, joined by one slash.

        Raises:
            ValueError: When the base address starts with neither ``http://`` nor ``https://``.
        """
        if not self.base_url.startswith(("http://", "https://")):
            self.logger.error("The base URL %r is not an HTTP address.", self.base_url)
            raise ValueError(
                f"Invalid base URL: {self.base_url!r}. "  # noqa: E501
                "It must start with http:// or https://."
            )
        return self.base_url.rstrip("/") + "/" + self.archive.name

    def sha256(self) -> str:
        """Hash the archive.

        Returns:
            str: The lower-case hexadecimal SHA-256 of the archive's bytes.

        Raises:
            FileNotFoundError: When the archive is missing.
        """
        if not self.archive.is_file():
            self.logger.error("The archive %s is missing.", self.archive)
            raise FileNotFoundError(f"The archive {self.archive} is missing.")
        digest = hashlib.sha256()
        with open(self.archive, "rb") as source:
            chunk = source.read(self.CHUNK_BYTES)
            while chunk:
                digest.update(chunk)
                chunk = source.read(self.CHUNK_BYTES)
        self.logger.debug("Hashed %s.", self.archive.name)
        return digest.hexdigest()

    def data(self) -> ScoopDocument:
        """Build the content of the manifest.

        Returns:
            ScoopDocument: The manifest, its fields in their written order.

        Raises:
            ValueError: When the version or the base address is invalid.
            FileNotFoundError: When the archive is missing.
            SEInvalidModelException: When a value does not fit the manifest.
        """
        name = self.archive.name
        stem = name[: -len(".zip")] if name.endswith(".zip") else name
        installer = {"url": self.url(), "hash": self.sha256(), "extract_dir": stem}
        document = ScoopDocument.model_validate(
            {
                "version": self.package_version(),
                "description": self.DESCRIPTION,
                "homepage": self.HOMEPAGE,
                "license": self.LICENSE,
                "architecture": {"64bit": installer},
                "bin": self.PROGRAM,
            }
        )
        self.logger.debug("Built the manifest of version %s.", document.version)
        return document

    def text(self) -> str:
        """Write the manifest as JSON.

        Returns:
            str: The indented JSON, ending with a newline.
        """
        return json.dumps(self.data().model_dump(mode="json", by_alias=True), indent=4) + "\n"

    def write(self, folder: Path) -> Path:
        """Write the manifest in a folder.

        Args:
            folder (Path): Folder of the bucket, created with its parents.

        Returns:
            Path: The manifest file.
        """
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / self.MANIFEST_NAME
        with open(path, "w", encoding="utf-8", newline="\n") as target:
            target.write(self.text())
        self.logger.info("Wrote %s.", path)
        return path

    @staticmethod
    def main() -> int:
        """Write the manifest of the archive named by the environment.

        Returns:
            int: 0 when the manifest is written, 2 when an input is refused.

        Notes:
            - The logs go to the standard error, so the standard output holds one sentence.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        base_url = os.environ.get("HSCAFFOLD_ARCHIVE_BASE_URL", "")
        if not base_url:
            sys.stdout.write("HSCAFFOLD_ARCHIVE_BASE_URL is not set.\n")
            return 2
        folder = Path(os.environ.get("HSCAFFOLD_ARCHIVE_FOLDER") or "build/archive")
        archives: List[Path] = sorted(folder.glob("*.zip"))
        if len(archives) != 1:
            sys.stdout.write(f"The folder {folder} must hold exactly one zip, and it holds {len(archives)}.\n")
            return 2
        manifest = ScoopManifest(archives[0], base_url, os.environ.get("HSCAFFOLD_RELEASE_VERSION") or None)
        try:
            version = manifest.data().version
        except (ValueError, FileNotFoundError, SEInvalidModelException) as error:
            sys.stdout.write(f"The manifest cannot be written: {error}\n")
            return 2
        path = manifest.write(Path(os.environ.get("HSCAFFOLD_SCOOP_BUCKET") or ScoopManifest.OUTPUT_FOLDER))
        sys.stdout.write(f"Wrote the manifest of version {version} to {path}.\n")
        output_path = os.environ.get("GITHUB_OUTPUT")
        if output_path:
            with open(output_path, "a", encoding="utf-8") as output:
                output.write(f"version={version}\n")
        return 0


if __name__ == "__main__":
    sys.exit(ScoopManifest.main())
