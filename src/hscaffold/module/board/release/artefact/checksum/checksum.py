from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.board.release.artefact.file.file import ArtefactFile
from hscaffold.module.board.release.artefact.exception import SEArtefactFileMissingError


class ArtefactChecksums:
    """The SHA-256 checksums of a release's built files (REQ-T02-07, BR-F6-11).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the checksum file.
        CHUNK_SIZE_BYTES (ClassVar[int]): The number of bytes read at once while hashing a file.
        logger (Logger): The logger of the checksums.
    """

    FILE_NAME: ClassVar[str] = "sha256sums.txt"
    CHUNK_SIZE_BYTES: ClassVar[int] = 1048576

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the checksums helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative_path(self, file: Path, root: Path) -> str:
        """Name an existing file relative to its root.

        Args:
            file (Path): The file.
            root (Path): The folder the file must be in.

        Returns:
            str: The POSIX path of the file, relative to ``root``.

        Raises:
            SEArtefactFileMissingError: If the file does not exist or is outside ``root``.

        Notes:
            - The folders of the file are resolved but not its name, so a link keeps the name it is published under.
            - **A link that leads outside the root is refused.**
        """
        if not file.is_file():
            self.logger.error("The built file %s does not exist.", file)
            raise SEArtefactFileMissingError(
                f"The built file {file} does not exist.",
                "Build the artefact before recording its checksums.",
            )
        resolved_root = root.resolve()
        named = file.parent.resolve() / file.name
        if not named.is_relative_to(resolved_root) or not file.resolve().is_relative_to(resolved_root):
            self.logger.error("The built file %s is outside %s.", file, root)
            raise SEArtefactFileMissingError(
                f"The built file {file} is outside {root}.",
                "Build the artefact below that folder.",
            )
        return named.relative_to(resolved_root).as_posix()

    def _sha256(self, file: Path) -> str:
        """Hash a file chunk by chunk.

        Args:
            file (Path): The file.

        Returns:
            str: The SHA-256 digest of its bytes, in lower-case hexadecimal.
        """
        digest = hashlib.sha256()
        with file.open(mode="rb") as stream:
            while chunk := stream.read(self.CHUNK_SIZE_BYTES):
                digest.update(chunk)
        self.logger.debug("Hashed %s.", file)
        return digest.hexdigest()

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]:
        """Find the built files that the patterns match.

        Args:
            folder (Path): The folder the patterns start from.
            patterns (Sequence[str]): The glob patterns of the files.

        Returns:
            List[Path]: The matching files, each once, sorted by POSIX path.

        Raises:
            SEArtefactFileMissingError: If a pattern matches no file.
        """
        found: List[Path] = []
        for pattern in patterns:
            matches = [path for path in folder.glob(pattern) if path.is_file()]
            if not matches:
                self.logger.error("The pattern %s matches no file in %s.", pattern, folder)
                raise SEArtefactFileMissingError(
                    f"The pattern {pattern} matches no file in {folder}.",
                    "Build the artefact, or correct the pattern.",
                )
            self.logger.debug("The pattern %s matches %d files.", pattern, len(matches))
            found.extend(matches)
        files = sorted(set(found), key=Path.as_posix)
        self.logger.info("Found %d built files in %s.", len(files), folder)
        return files

    def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]:
        """Record the checksum of each built file of an artefact.

        Args:
            artefact (str): The name of the artefact.
            files (Sequence[Path]): The built files.
            root (Path): The folder the files are in, which their recorded paths start from.

        Returns:
            List[ArtefactFile]: One record per file, in the order given.

        Raises:
            SEArtefactFileMissingError: If a file does not exist or is outside ``root``.
        """
        records = [
            ArtefactFile(artefact=artefact, path=self._relative_path(file, root), sha256=self._sha256(file))
            for file in files
        ]
        self.logger.info("Recorded %d checksums of the artefact %s.", len(records), artefact)
        return records

    def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path:
        """Write the checksum file of the built files.

        Args:
            files (Sequence[ArtefactFile]): The records of the files.
            out_dir (Path): The folder to write in, created when it is missing.

        Returns:
            Path: The checksum file.

        Notes:
            - One line per file, sorted by path, with line feed endings on every system.
        """
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / self.FILE_NAME
        with open(target, "w", encoding="utf-8", newline="\n") as stream:
            stream.writelines(f"{file.sha256}  {file.path}\n" for file in sorted(files, key=lambda file: file.path))
        self.logger.info("Wrote %d checksums to %s.", len(files), target)
        return target
