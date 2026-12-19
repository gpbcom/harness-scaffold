from __future__ import annotations

# Standard library imports
import importlib.metadata
import platform
import sys
import tarfile
import zipfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup


class BuildArchive:
    """Pack the frozen build into one archive per system.

    Attributes:
        DISTRIBUTION (str): Name of the installed distribution whose version names the archive.
        PROGRAM (str): Name of the program, the start of the archive's name.
        BUILD_FOLDER (str): Folder of the frozen build, relative to the repository root.
        ARCHIVE_FOLDER (str): Folder the archive is written to, relative to the repository root.
        SYSTEMS (Dict[str, str]): Label of each ``sys.platform`` the build runs on.
        MACHINES (Dict[str, str]): Label of each machine name, in lower case.
        root (Path): Repository root.
        version (str): Version of the distribution.
        system (str): The ``sys.platform`` value of the build.
        machine (str): The machine name of the build.
        logger (Logger): Logger of the archive.

    Notes:
        - The name ``hscaffold-<version>-<os>-<arch>`` is Proposed in REQ-T10-01 and used here for the CI artefact.
        - The folder is named ``packaging``, so it is never imported as a package.
    """

    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    PROGRAM: ClassVar[str] = "hscaffold"
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    ARCHIVE_FOLDER: ClassVar[str] = "build/archive"
    SYSTEMS: ClassVar[Dict[str, str]] = {"win32": "windows", "darwin": "macos", "linux": "linux"}
    MACHINES: ClassVar[Dict[str, str]] = {
        "x86_64": "x86_64",
        "amd64": "x86_64",
        "arm64": "arm64",
        "aarch64": "arm64",
    }

    def __init__(
        self,
        root: Optional[Path] = None,
        version: Optional[str] = None,
        system: Optional[str] = None,
        machine: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the archive builder.

        Args:
            root (Optional[Path]): Repository root, two folders above this file when ``None``.
            version (Optional[str]): Version of the distribution, the installed one when ``None``.
            system (Optional[str]): The ``sys.platform`` value, the running one when ``None``.
            machine (Optional[str]): The machine name, the running one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root if root is not None else Path(__file__).resolve().parents[2]
        self.version = version if version is not None else importlib.metadata.version(self.DISTRIBUTION)
        self.system = system if system is not None else sys.platform
        self.machine = machine if machine is not None else platform.machine()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, build: Path) -> List[Path]:
        """List the files of the build.

        Args:
            build (Path): Folder of the frozen build.

        Returns:
            List[Path]: Every file below the folder, sorted.
        """
        return sorted(path for path in build.rglob("*") if path.is_file() or path.is_symlink())

    def _write_tar(self, target: Path, build: Path, top: str) -> None:
        """Write a gzip tar archive, keeping the file modes.

        Args:
            target (Path): Archive to write.
            build (Path): Folder of the frozen build.
            top (str): Name of the archive's one top folder.
        """
        with tarfile.open(target, "w:gz") as archive:
            for path in self._files(build):
                archive.add(path, arcname=f"{top}/{path.relative_to(build).as_posix()}", recursive=False)

    def _write_zip(self, target: Path, build: Path, top: str) -> None:
        """Write a zip archive, keeping the file modes.

        Args:
            target (Path): Archive to write.
            build (Path): Folder of the frozen build.
            top (str): Name of the archive's one top folder.
        """
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in self._files(build):
                info = zipfile.ZipInfo.from_file(path, f"{top}/{path.relative_to(build).as_posix()}")
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, path.read_bytes())

    ############################
    # Publicly Exposed Methods #
    ############################

    def name(self) -> str:
        """Name the archive, without its suffix.

        Returns:
            str: ``hscaffold-<version>-<os>-<arch>``.

        Raises:
            ValueError: When the system or the machine is not a known one.
        """
        if self.system not in self.SYSTEMS:
            self.logger.error("Unknown system %r.", self.system)
            raise ValueError(f"Unknown system: {self.system!r}. Must be one of {sorted(self.SYSTEMS)}.")  # noqa: E501
        if self.machine.lower() not in self.MACHINES:
            self.logger.error("Unknown machine %r.", self.machine)
            raise ValueError(f"Unknown machine: {self.machine!r}. Must be one of {sorted(self.MACHINES)}.")  # noqa: E501
        return f"{self.PROGRAM}-{self.version}-{self.SYSTEMS[self.system]}-{self.MACHINES[self.machine.lower()]}"

    def suffix(self) -> str:
        """Give the suffix of the archive.

        Returns:
            str: ``.zip`` on Windows, ``.tar.gz`` elsewhere.
        """
        return ".zip" if self.system == "win32" else ".tar.gz"

    def write(self) -> Path:
        """Write the archive of the frozen build, replacing one of the same name.

        Returns:
            Path: The absolute path of the archive.

        Raises:
            FileNotFoundError: When the build folder is missing or holds no ``LICENSE`` file.
            ValueError: When the system or the machine is not a known one.
        """
        top = self.name()
        build = self.root / self.BUILD_FOLDER
        if not build.is_dir():
            self.logger.error("The build folder %s is missing.", build)
            raise FileNotFoundError(f"Missing build folder: {build}.")
        if not (build / "LICENSE").is_file():
            self.logger.error("The build folder %s holds no LICENSE file.", build)
            raise FileNotFoundError(f"Missing licence file: {build / 'LICENSE'}.")
        target = (self.root / self.ARCHIVE_FOLDER / (top + self.suffix())).absolute()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.unlink(missing_ok=True)
        if self.system == "win32":
            self._write_zip(target, build, top)
        else:
            self._write_tar(target, build, top)
        self.logger.info("Wrote the archive %s.", target)
        return target

    @staticmethod
    def main() -> None:
        """Write the archive of the frozen build.

        Notes:
            - The logs go to the standard error.
        """
        LogSetup(mask=SecretMask()).configure()
        builder = BuildArchive()
        path = builder.write()
        builder.logger.info("Archive ready at %s.", path)


if __name__ == "__main__":
    BuildArchive.main()
