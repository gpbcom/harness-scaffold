from __future__ import annotations

# Standard library imports
import gzip
import io
import tarfile
import zipfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.module.board.release.artefact.exception import SEArtefactFileMissingError


class ArtefactArchive:
    """The ``.tar.gz`` and ``.zip`` archives of an archive artefact (REQ-T02-07).

    Attributes:
        TIMESTAMP_S (ClassVar[int]): The modification time of every tar member, 1980-01-01T00:00:00Z.
        ZIP_DATE (ClassVar[Tuple[int, int, int, int, int, int]]): The date of every zip entry, the same instant.
        FILE_MODE (ClassVar[int]): The mode of every member.
        ZIP_SYSTEM (ClassVar[int]): The system every zip entry says it was made on, Unix.
        SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of the two archives, the tar first.
        COMPRESSION_LEVEL (ClassVar[int]): The deflate level of both archives.
        logger (Logger): The logger of the archives.

    Notes:
        - **The bytes depend only on the names and the contents of the files**, never on the system, the file
          times, the modes or the order of a listing.
        - **A link that leads outside the project is refused**, so that no file of the machine is published.
    """

    TIMESTAMP_S: ClassVar[int] = 315532800
    ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)
    FILE_MODE: ClassVar[int] = 0o644
    ZIP_SYSTEM: ClassVar[int] = 3
    SUFFIXES: ClassVar[Tuple[str, ...]] = (".tar.gz", ".zip")
    COMPRESSION_LEVEL: ClassVar[int] = 9

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the archive maker.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _matches(self, folder: Path, path: str) -> List[Path]:
        """Find the files one path of an artefact gives.

        Args:
            folder (Path): The folder of the artefact.
            path (str): A file, a folder or a glob pattern, relative to the folder.

        Returns:
            List[Path]: The file, every file below the folder or every file the pattern matches.

        Raises:
            SEArtefactFileMissingError: If the path gives no file.
        """
        target = folder / path
        try:
            if target.is_file():
                candidates = [target]
            elif target.is_dir():
                candidates = list(target.rglob("*"))
            else:
                candidates = list(folder.glob(path))
        except ValueError as error:
            self.logger.error("The path %s is not a valid pattern.", path)
            raise SEArtefactFileMissingError(
                f"The path {path} is not a valid pattern.", "Correct the path in release.artefacts.paths."
            ) from error
        files = [candidate for candidate in candidates if candidate.is_file()]
        if not files:
            self.logger.error("The path %s gives no file.", path)
            raise SEArtefactFileMissingError(
                f"The path {path} gives no file.", "Correct the path, or build the files before the release."
            )
        self.logger.debug("The path %s gives %d files.", path, len(files))
        return files

    def _write_tar(self, target: Path, contents: List[Tuple[str, bytes]]) -> None:
        """Write the ``.tar.gz`` archive.

        Args:
            target (Path): The file to write.
            contents (List[Tuple[str, bytes]]): The name and the bytes of each member, in order.
        """
        buffer = io.BytesIO()
        with (
            gzip.GzipFile(
                filename="", mode="wb", compresslevel=self.COMPRESSION_LEVEL, fileobj=buffer, mtime=0
            ) as compressed,
            tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT, encoding="utf-8") as archive,
        ):
            for name, content in contents:
                member = tarfile.TarInfo(name)
                member.size = len(content)
                member.mtime = self.TIMESTAMP_S
                member.mode = self.FILE_MODE
                member.uid = 0
                member.gid = 0
                member.uname = ""
                member.gname = ""
                archive.addfile(member, io.BytesIO(content))
        target.write_bytes(buffer.getvalue())
        self.logger.info("Wrote %s.", target)

    def _write_zip(self, target: Path, contents: List[Tuple[str, bytes]]) -> None:
        """Write the ``.zip`` archive.

        Args:
            target (Path): The file to write.
            contents (List[Tuple[str, bytes]]): The name and the bytes of each member, in order.
        """
        with zipfile.ZipFile(target, "w") as archive:
            for name, content in contents:
                entry = zipfile.ZipInfo(name, date_time=self.ZIP_DATE)
                entry.create_system = self.ZIP_SYSTEM
                entry.external_attr = self.FILE_MODE << 16
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, content, compresslevel=self.COMPRESSION_LEVEL)
        self.logger.info("Wrote %s.", target)

    ############################
    # Publicly Exposed Methods #
    ############################

    def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]:
        """List the files of an archive artefact.

        Args:
            root (Path): The root of the project.
            artefact (ReleaseArtefactConfig): The archive artefact.

        Returns:
            List[str]: The POSIX paths relative to the folder of the artefact, sorted, each listed once.

        Raises:
            SEArtefactFileMissingError: If a path gives no file, or a file is outside the project.
        """
        folder = root / artefact.folder
        project = root.resolve()
        members = set()
        for path in artefact.paths:
            for file in self._matches(folder, path):
                member = file.relative_to(folder).as_posix()
                if not file.resolve().is_relative_to(project):
                    self.logger.error("The file %s is outside the project.", member)
                    raise SEArtefactFileMissingError(
                        f"The file {member} is outside the project.",
                        "Replace the link with a file of the project, or remove it from the paths.",
                    )
                members.add(member)
        self.logger.debug("The artefact %s has %d members.", artefact.name, len(members))
        return sorted(members)

    def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]:
        """Make the two archives of an archive artefact.

        Args:
            root (Path): The root of the project.
            artefact (ReleaseArtefactConfig): The archive artefact.
            version (str): The version of the release.
            out_dir (Path): The folder the archives are written in, created when absent.

        Returns:
            List[Path]: The ``.tar.gz`` then the ``.zip``.

        Raises:
            SEArtefactFileMissingError: If a path gives no file, or a file is outside the project.
        """
        folder = root / artefact.folder
        stem = f"{artefact.name}-{version}"
        contents = [(f"{stem}/{member}", (folder / member).read_bytes()) for member in self.members(root, artefact)]
        self.logger.debug("Archiving %d files as %s.", len(contents), stem)
        out_dir.mkdir(parents=True, exist_ok=True)
        tar_path, zip_path = [out_dir / f"{stem}{suffix}" for suffix in self.SUFFIXES]
        self._write_tar(tar_path, contents)
        self._write_zip(zip_path, contents)
        return [tar_path, zip_path]
