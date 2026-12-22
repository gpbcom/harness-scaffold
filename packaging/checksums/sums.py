from __future__ import annotations

# Standard library imports
import hashlib
import logging
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional


class ChecksumFile:
    """The SHA256SUMS file of a release folder: one line per artefact.

    Attributes:
        NAME (str): Name of the checksum file.
        CHUNK_SIZE_B (int): Size, in bytes, of the chunks a file is read in.
        FOLDER (str): Default release folder, when ``HSCAFFOLD_RELEASE_FOLDER`` is not set.
        KINDS (List[str]): Kinds every release must hold.
        folder (Path): Release folder.
        logger (Logger): Logger of the file.

    Notes:
        - The release workflow runs this file by path with ``uv run --no-project python``, so it uses the standard
          library only and is never imported as a package.
        - The file passes ``sha256sum -c``, ``shasum -a 256 -c`` and the comparison of ``verify.ps1``.
    """

    NAME: ClassVar[str] = "SHA256SUMS"
    CHUNK_SIZE_B: ClassVar[int] = 1048576
    FOLDER: ClassVar[str] = "release"
    KINDS: ClassVar[List[str]] = ["archive", "wheel", "sdist"]

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the file's description.

        Args:
            folder (Path): Release folder.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind(self, name: str) -> Optional[str]:
        """Classify an artefact by its name.

        Args:
            name (str): File name.

        Returns:
            Optional[str]: ``archive``, ``wheel``, ``sdist`` or ``None`` when the name fits no kind.
        """
        if name.startswith("hscaffold-") and name.endswith((".tar.gz", ".zip")):
            return "archive"
        if name.endswith(".whl"):
            return "wheel"
        if name.startswith(("harness_scaffold-", "harness-scaffold-")) and name.endswith(".tar.gz"):
            return "sdist"
        return None

    def artefacts(self) -> List[Path]:
        """List the files to sum.

        Returns:
            List[Path]: The regular files at the top of the folder, sorted by name, without the checksum file.

        Raises:
            FileNotFoundError: When the folder does not exist.
            ValueError: When a file is of no kind, or a kind has no file.
        """
        if not self.folder.is_dir():
            self.logger.error("The folder %s does not exist.", self.folder)
            raise FileNotFoundError(f"The release folder {self.folder} does not exist.")
        found = sorted(
            (path for path in self.folder.iterdir() if path.is_file() and path.name != self.NAME),
            key=lambda path: path.name,
        )
        present: Dict[str, int] = {}
        for path in found:
            kind = self.kind(path.name)
            if kind is None:
                self.logger.error("The file %s is of no kind.", path.name)
                raise ValueError(f"The file {path.name} is of no known kind.")
            present[kind] = present.get(kind, 0) + 1
        missing = [kind for kind in self.KINDS if kind not in present]
        if missing:
            self.logger.error("The release lacks %s.", ", ".join(missing))
            raise ValueError(
                f"The release lacks a file of each of these kinds: {', '.join(missing)}. "  # noqa: E501
                f"Build every artefact before summing them."
            )
        return found

    def digest(self, path: Path) -> str:
        """Hash one file.

        Args:
            path (Path): File to hash.

        Returns:
            str: Lower-case hexadecimal SHA-256 of the file.
        """
        self.logger.debug("Hashing %s.", path.name)
        sha = hashlib.sha256()
        with open(path, "rb") as source:
            for chunk in iter(lambda: source.read(self.CHUNK_SIZE_B), b""):
                sha.update(chunk)
        return sha.hexdigest()

    def lines(self) -> List[str]:
        """Build the lines of the file.

        Returns:
            List[str]: One ``<digest>  <name>`` per artefact.

        Raises:
            FileNotFoundError: When the folder does not exist.
            ValueError: When a file is of no kind, or a kind has no file.
        """
        return [f"{self.digest(path)}  {path.name}" for path in self.artefacts()]

    def write(self) -> Path:
        """Write the checksum file, replacing an existing one.

        Returns:
            Path: Path of the file written.

        Raises:
            FileNotFoundError: When the folder does not exist.
            ValueError: When a file is of no kind, or a kind has no file.
        """
        lines = self.lines()
        target = self.folder / self.NAME
        with open(target, "w", encoding="utf-8", newline="\n") as output:
            output.write("".join(f"{line}\n" for line in lines))
        self.logger.info("Wrote %s with %d lines.", target, len(lines))
        return target

    @staticmethod
    def main() -> int:
        """Write the checksum file of the folder named by the environment.

        Returns:
            int: 0 when the file is written, 1 when the folder or a file is refused.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        folder = os.environ.get("HSCAFFOLD_RELEASE_FOLDER") or ChecksumFile.FOLDER
        checksums = ChecksumFile(Path(folder))
        try:
            path = checksums.write()
        except (FileNotFoundError, ValueError) as error:
            sys.stdout.write(f"{error}\n")
            return 1
        count = len(path.read_text(encoding="utf-8").splitlines())
        sentence = f"Wrote {ChecksumFile.NAME} with {count} lines in {folder}."
        sys.stdout.write(sentence + "\n")
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write(sentence + "\n")
        return 0


if __name__ == "__main__":
    sys.exit(ChecksumFile.main())
