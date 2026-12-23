from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple


class ReleaseAssets:
    """The files one version of the release must hold, checked against a folder and the GitHub release.

    Attributes:
        PROGRAM (str): Name the archives start with.
        DISTRIBUTION (str): Name the wheel and the source distribution start with.
        ARCHIVES (Tuple[str, ...]): Platform and extension of each archive.
        SUMS (str): Name of the checksum file.
        PREFIXES (Tuple[str, ...]): Starts of the names that belong to some version of the product.
        FOLDER (str): Default release folder, when ``HSCAFFOLD_RELEASE_FOLDER`` is not set.
        version (str): Version of the release, without surrounding blanks.
        logger (Logger): Logger of the assets.

    Notes:
        - The release workflow runs this file by path with ``uv run --no-project python``, so it uses the standard
          library only and is never imported as a package.
        - The list of attached assets lets a second run complete a half-published release and publish nothing twice.
    """

    PROGRAM: ClassVar[str] = "hscaffold"
    DISTRIBUTION: ClassVar[str] = "harness_scaffold"
    ARCHIVES: ClassVar[Tuple[str, ...]] = ("linux-x86_64.tar.gz", "macos-arm64.tar.gz", "windows-x86_64.zip")
    SUMS: ClassVar[str] = "SHA256SUMS"
    PREFIXES: ClassVar[Tuple[str, ...]] = ("hscaffold-", "harness_scaffold-", "harness-scaffold-")
    FOLDER: ClassVar[str] = "release"

    def __init__(self, version: str, logger: Optional[Logger] = None) -> None:
        """Create the description of a release.

        Args:
            version (str): Version of the release.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.version = version.strip()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check(self, present: List[str]) -> int:
        """Check that the folder holds every file of the version and none of another.

        Args:
            present (List[str]): Names of the files of the release folder.

        Returns:
            int: 0 when the folder is complete and clean, 1 otherwise.
        """
        missing = self.missing(present)
        unexpected = self.unexpected(present)
        for name in missing:
            sys.stdout.write(f"Missing: {name}\n")
        for name in unexpected:
            sys.stdout.write(f"Not of version {self.version}: {name}\n")
        if missing or unexpected:
            self.logger.warning("The release folder lacks %d files and holds %d others.", len(missing), len(unexpected))
            return 1
        sentence = f"The release folder holds the {len(self.expected())} files of version {self.version}."
        sys.stdout.write(sentence + "\n")
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write(sentence + "\n")
        self.logger.info("Checked the release folder of version %s.", self.version)
        return 0

    def _complete(self, present: List[str], attached_path: Path) -> int:
        """List the files still to attach to the GitHub release.

        Args:
            present (List[str]): Names of the files of the release folder.
            attached_path (Path): File holding one attached asset name per line.

        Returns:
            int: 0 when the names are listed, 1 when the list or a file to attach does not exist.
        """
        if not attached_path.is_file():
            self.logger.warning("The list of attached assets %s does not exist.", attached_path)
            sys.stdout.write(f"The list of attached assets {attached_path} does not exist.\n")
            return 1
        lines = attached_path.read_text(encoding="utf-8").splitlines()
        pending = self.missing([line.strip() for line in lines if line.strip()])
        absent = [name for name in pending if name not in present]
        if absent:
            for name in absent:
                sys.stdout.write(f"Missing: {name}\n")
            self.logger.warning("The release folder lacks %d files still to attach.", len(absent))
            return 1
        for name in pending:
            sys.stdout.write(name + "\n")
        self.logger.info("Listed %d files still to attach.", len(pending))
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def expected(self) -> List[str]:
        """List the names of the files the release must hold.

        Returns:
            List[str]: The archives, the wheel, the source distribution and the checksum file.

        Raises:
            ValueError: When the version is blank.
        """
        if not self.version:
            self.logger.error("The release version is blank.")
            raise ValueError("The release version is blank.")
        archives = [f"{self.PROGRAM}-{self.version}-{archive}" for archive in self.ARCHIVES]
        self.logger.debug("Naming the files of version %s.", self.version)
        return [
            *archives,
            f"{self.DISTRIBUTION}-{self.version}-py3-none-any.whl",
            f"{self.DISTRIBUTION}-{self.version}.tar.gz",
            self.SUMS,
        ]

    def missing(self, present: List[str]) -> List[str]:
        """List the expected names that are not present.

        Args:
            present (List[str]): Names that are there.

        Returns:
            List[str]: The absent names, in expected order.

        Raises:
            ValueError: When the version is blank.
        """
        return [name for name in self.expected() if name not in present]

    def unexpected(self, present: List[str]) -> List[str]:
        """List the names of the product that this version does not expect.

        Args:
            present (List[str]): Names that are there.

        Returns:
            List[str]: The names of another version or platform, sorted.

        Raises:
            ValueError: When the version is blank.
        """
        expected = self.expected()
        return sorted(name for name in present if name.startswith(self.PREFIXES) and name not in expected)

    def names(self, folder: Path) -> List[str]:
        """List the files at the top of a release folder.

        Args:
            folder (Path): Release folder.

        Returns:
            List[str]: The names of its regular files, sorted.

        Raises:
            FileNotFoundError: When the folder does not exist.
        """
        if not folder.is_dir():
            self.logger.error("The folder %s does not exist.", folder)
            raise FileNotFoundError(f"The release folder {folder} does not exist.")
        self.logger.debug("Listing %s.", folder)
        return sorted(path.name for path in folder.iterdir() if path.is_file())

    @staticmethod
    def main() -> int:
        """Check the release folder named by the environment, or list what is still to attach.

        Returns:
            int: 0 on success, 1 when a file or a folder is refused, 2 when no version is given.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
            - ``HSCAFFOLD_ATTACHED`` selects the list of files still to attach.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        assets = ReleaseAssets(os.environ.get("HSCAFFOLD_RELEASE_VERSION", ""))
        if not assets.version:
            sys.stdout.write("HSCAFFOLD_RELEASE_VERSION is not set.\n")
            return 2
        folder = Path(os.environ.get("HSCAFFOLD_RELEASE_FOLDER") or ReleaseAssets.FOLDER)
        try:
            present = assets.names(folder)
        except FileNotFoundError as error:
            sys.stdout.write(f"{error}\n")
            return 1
        attached = os.environ.get("HSCAFFOLD_ATTACHED")
        assets.logger.debug("Reading the release of version %s in %s.", assets.version, folder)
        if attached:
            return assets._complete(present, Path(attached))
        return assets._check(present)


if __name__ == "__main__":
    sys.exit(ReleaseAssets.main())
