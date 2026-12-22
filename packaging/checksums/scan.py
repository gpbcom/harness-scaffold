from __future__ import annotations

# Standard library imports
import logging
import os
import re
import sys
import tarfile
import zipfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple


class SecretScan:
    """Search of the release folder for a credential, a token or a private key.

    Attributes:
        PATTERNS (Tuple[Tuple[str, str], ...]): The kind and the regular expression of each secret searched.
        FOLDER (str): Default release folder, the default of ``HSCAFFOLD_RELEASE_FOLDER``.
        folder (Path): The release folder scanned.
        file_count (int): Number of files the last call of ``findings`` scanned.
        logger (Logger): Logger of the scan.

    Notes:
        - The release workflow runs this file by path with ``uv run --no-project python``, so it uses the standard
          library only and is never imported as a package.
        - **The matched text is never written**, not to the standard output, the standard error or a log line: a
          finding names its location and its kind only, so that the scan itself leaks nothing.
        - The private key pattern needs a base64 body, so that the header literals of bundled libraries are no finding.
        - Every archive member is read in memory, as the frozen archives are tens of megabytes.
    """

    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\r\n]+[A-Za-z0-9+/=]{40,}"),
        ("github-token", r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})"),
        ("gitlab-token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
        ("aws-key", r"\bAKIA[0-9A-Z]{16}\b"),
        ("api-key", r"\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})"),
        ("pypi-token", r"\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}"),
    )
    FOLDER: ClassVar[str] = "release"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the scan.

        Args:
            folder (Path): Release folder to scan.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.file_count = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]:
        """Search one block of bytes for every kind of secret.

        Args:
            location (str): Where the bytes come from.
            data (bytes): The bytes to search.

        Returns:
            List[Tuple[str, str]]: The location and the kind of each kind that matches, in ``PATTERNS`` order.
        """
        text = data.decode("latin-1")
        found: List[Tuple[str, str]] = []
        for kind, pattern in self.PATTERNS:
            if re.search(pattern, text):
                self.logger.warning("Credential of kind %s found in %s.", kind, location)
                found.append((location, kind))
        return found

    def scan_file(self, path: Path) -> List[Tuple[str, str]]:
        """Search one file, and every member of an archive.

        Args:
            path (Path): The file to search.

        Returns:
            List[Tuple[str, str]]: The location and the kind of each finding.

        Raises:
            zipfile.BadZipFile: When a ``.zip`` or ``.whl`` is broken.
            tarfile.TarError: When a ``.tar.gz`` is broken.
        """
        self.logger.debug("Scanning %s.", path.name)
        found: List[Tuple[str, str]] = []
        try:
            if path.name.endswith((".zip", ".whl")):
                with zipfile.ZipFile(path) as archive:
                    for info in archive.infolist():
                        if info.is_dir():
                            continue
                        found.extend(self.scan_bytes(f"{path.name}!{info.filename}", archive.read(info)))
            elif path.name.endswith(".tar.gz"):
                with tarfile.open(path, "r:gz") as tar:
                    for member in tar:
                        if not member.isreg():
                            continue
                        stream = tar.extractfile(member)
                        data = stream.read() if stream is not None else b""
                        found.extend(self.scan_bytes(f"{path.name}!{member.name}", data))
            else:
                found.extend(self.scan_bytes(path.name, path.read_bytes()))
        except (zipfile.BadZipFile, tarfile.TarError):
            self.logger.error("The archive %s is broken.", path.name)
            raise
        return found

    def findings(self) -> List[Tuple[str, str]]:
        """Search every regular file at the top of the folder.

        Returns:
            List[Tuple[str, str]]: The location and the kind of each finding.

        Raises:
            FileNotFoundError: When the folder does not exist.
        """
        if not self.folder.is_dir():
            self.logger.error("The release folder %s does not exist.", self.folder)
            raise FileNotFoundError(str(self.folder))
        files = sorted((entry for entry in self.folder.iterdir() if entry.is_file()), key=lambda entry: entry.name)
        found: List[Tuple[str, str]] = []
        for entry in files:
            found.extend(self.scan_file(entry))
        self.logger.info("Scanned %d files of %s.", len(files), self.folder)
        self.file_count = len(files)
        return found

    @staticmethod
    def main() -> int:
        """Scan the folder named by the environment and write the findings.

        Returns:
            int: 0 when nothing is found, 1 when a credential is found, 2 when the folder is missing.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        folder = Path(os.environ.get("HSCAFFOLD_RELEASE_FOLDER") or SecretScan.FOLDER)
        scan = SecretScan(folder)
        try:
            found = scan.findings()
        except FileNotFoundError:
            sys.stdout.write(f"Missing release folder: {folder}.\n")
            return 2
        if found:
            for location, kind in found:
                sys.stdout.write(f"{location}: {kind}\n")
            return 1
        sys.stdout.write(f"No credential in {scan.file_count} files of {folder}.\n")
        return 0


if __name__ == "__main__":
    sys.exit(SecretScan.main())
