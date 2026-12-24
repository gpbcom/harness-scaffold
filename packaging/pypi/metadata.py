from __future__ import annotations

# Standard library imports
import configparser
import logging
import os
import sys
import tarfile
import zipfile
from email.parser import Parser
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.packaging.pypi.header.header import MetadataHeader
from hscaffold.model.core.packaging.pypi.script.script import ConsoleScript


class DistributionMetadata:
    """Check of the metadata of the built wheel and source package.

    Attributes:
        NAME (str): Name the distribution must hold.
        LICENCE (str): Licence expression the distribution must hold.
        REQUIRES_PYTHON (str): Python versions the distribution must require.
        SCRIPT_NAME (str): Name of the console script the wheel must hold.
        SCRIPT_TARGET (str): Target of the console script.
        URL_LABELS (Tuple[str, ...]): Labels every ``Project-URL`` header set must hold.
        LICENCE_FILE (str): Name of the licence file both archives must hold.
        folder (Path): Folder holding the built files.
        logger (Logger): Logger of the check.

    Notes:
        - It reads the files that ``uv build`` wrote to ``dist/`` and lists every way their metadata misses what PyPI
          must receive.
        - It runs with the project, as it returns the models of ``hscaffold.model.core.packaging.pypi``.
        - The folder is named ``packaging``, so the script is loaded by path and never imported as a package.
    """

    NAME: ClassVar[str] = "harness-scaffold"
    LICENCE: ClassVar[str] = "Apache-2.0"
    REQUIRES_PYTHON: ClassVar[str] = ">=3.11"
    SCRIPT_NAME: ClassVar[str] = "hscaffold"
    SCRIPT_TARGET: ClassVar[str] = "hscaffold.command.hscaffold:HscaffoldCommand.main"
    URL_LABELS: ClassVar[Tuple[str, ...]] = ("Homepage", "Repository", "Issues")
    LICENCE_FILE: ClassVar[str] = "LICENSE"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            folder (Path): Folder holding the built files.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _only(self, pattern: str) -> Path:
        """Find the one file of the folder that matches a pattern.

        Args:
            pattern (str): Glob pattern of the file.

        Returns:
            Path: The file.

        Raises:
            FileNotFoundError: When no file matches.
            ValueError: When several files match.
        """
        found = sorted(self.folder.glob(pattern))
        self.logger.debug("Found %d files matching %s in %s.", len(found), pattern, self.folder)
        if not found:
            self.logger.error("No file matches %s in %s.", pattern, self.folder)
            raise FileNotFoundError(f"No file matches {pattern} in {self.folder}.")
        if len(found) > 1:
            self.logger.error("%d files match %s in %s.", len(found), pattern, self.folder)
            raise ValueError(f"{len(found)} files match {pattern} in {self.folder}.")
        return found[0]

    def _names(self, path: Path) -> List[str]:
        """List the members of an archive.

        Args:
            path (Path): Wheel or source package.

        Returns:
            List[str]: The member names.
        """
        if path.name.endswith(".whl"):
            with zipfile.ZipFile(path) as wheel:
                return wheel.namelist()
        with tarfile.open(path, "r:gz") as sdist:
            return sdist.getnames()

    def _read(self, path: Path, member: str) -> str:
        """Read one member of an archive.

        Args:
            path (Path): Wheel or source package.
            member (str): Name of the member.

        Returns:
            str: The member's text.
        """
        if path.name.endswith(".whl"):
            with zipfile.ZipFile(path) as wheel:
                return wheel.read(member).decode("utf-8")
        with tarfile.open(path, "r:gz") as sdist:
            extracted = sdist.extractfile(member)
            if extracted is None:
                return ""
            return extracted.read().decode("utf-8")

    def _first(self, headers: Sequence[MetadataHeader], key: str) -> Optional[str]:
        """Give the first value of a header.

        Args:
            headers (Sequence[MetadataHeader]): Parsed headers.
            key (str): Header name.

        Returns:
            Optional[str]: The first value, ``None`` when the header is missing.
        """
        return next((header.values[0] for header in headers if header.name == key), None)

    def _field(self, file: str, headers: Sequence[MetadataHeader], key: str, expected: str) -> List[str]:
        """Check that one header holds the expected value.

        Args:
            file (str): Name of the archive.
            headers (Sequence[MetadataHeader]): Parsed headers.
            key (str): Header name.
            expected (str): Expected value.

        Returns:
            List[str]: The problem, empty when there is none.
        """
        found = self._first(headers, key)
        if found == expected:
            return []
        return [f"{file}: {key} is {found!r}, not {expected!r}."]

    def _urls(self, file: str, headers: Sequence[MetadataHeader]) -> List[str]:
        """List the project URL labels that are missing.

        Args:
            file (str): Name of the archive.
            headers (Sequence[MetadataHeader]): Parsed headers.

        Returns:
            List[str]: One problem per missing label.
        """
        labels = {
            value.split(",")[0].strip() for header in headers if header.name == "Project-URL" for value in header.values
        }
        return [f"{file}: Project-URL {label} is missing." for label in self.URL_LABELS if label not in labels]

    def _licence_file(self, path: Path) -> List[str]:
        """Check that an archive holds the licence file.

        Args:
            path (Path): Wheel or source package.

        Returns:
            List[str]: The problem, empty when there is none.
        """
        names = self._names(path)
        if path.name.endswith(".whl"):
            present = any(name.endswith(f".dist-info/licenses/{self.LICENCE_FILE}") for name in names)
        else:
            tops = {name.split("/")[0] for name in names}
            present = len(tops) == 1 and f"{next(iter(tops))}/{self.LICENCE_FILE}" in names
        if present:
            return []
        return [f"{path.name}: the licence file {self.LICENCE_FILE} is missing."]

    ############################
    # Publicly Exposed Methods #
    ############################

    def wheel(self) -> Path:
        """Find the wheel.

        Returns:
            Path: The one ``*.whl`` of the folder.

        Raises:
            FileNotFoundError: When there is none.
            ValueError: When there are several.
        """
        return self._only("*.whl")

    def sdist(self) -> Path:
        """Find the source package.

        Returns:
            Path: The one ``*.tar.gz`` of the folder.

        Raises:
            FileNotFoundError: When there is none.
            ValueError: When there are several.
        """
        return self._only("*.tar.gz")

    def headers(self, path: Path) -> List[MetadataHeader]:
        """Read the core metadata of an archive.

        Args:
            path (Path): Wheel or source package.

        Returns:
            List[MetadataHeader]: Each header once, in the order it first appears, with its values in file order.

        Raises:
            ValueError: When the path ends neither ``.whl`` nor ``.tar.gz``.
            FileNotFoundError: When the archive has no metadata member.
        """
        names = self._names(path) if path.name.endswith((".whl", ".tar.gz")) else []
        if path.name.endswith(".whl"):
            members = [name for name in names if name.count("/") == 1 and name.endswith(".dist-info/METADATA")]
        elif path.name.endswith(".tar.gz"):
            members = [name for name in names if name.count("/") == 1 and name.endswith("/PKG-INFO")]
        else:
            self.logger.error("%s is neither a wheel nor a source package.", path.name)
            raise ValueError(f"{path.name} is neither a wheel nor a source package.")
        if not members:
            self.logger.error("%s has no metadata member.", path.name)
            raise FileNotFoundError(f"{path.name} has no metadata member.")
        message = Parser().parsestr(self._read(path, members[0]))
        result = [
            MetadataHeader(name=key, values=[str(value) for value in message.get_all(key, [])])
            for key in dict.fromkeys(message.keys())
        ]
        self.logger.debug("Read %d headers of %s.", len(result), path.name)
        return result

    def scripts(self) -> List[ConsoleScript]:
        """Read the console scripts of the wheel.

        Returns:
            List[ConsoleScript]: The scripts in file order, empty when there is none.
        """
        wheel = self.wheel()
        members = [name for name in self._names(wheel) if name.count("/") == 1 and name.endswith("/entry_points.txt")]
        if not members:
            self.logger.debug("%s has no entry points.", wheel.name)
            return []
        parser = configparser.ConfigParser(interpolation=None)
        parser.optionxform = str  # type: ignore[assignment,method-assign]
        parser.read_string(self._read(wheel, members[0]))
        if not parser.has_section("console_scripts"):
            return []
        return [ConsoleScript(name=key, target=value) for key, value in parser.items("console_scripts")]

    def version(self) -> str:
        """Read the version of the wheel.

        Returns:
            str: The ``Version`` header, empty when it is missing.
        """
        return self._first(self.headers(self.wheel()), "Version") or ""

    def problems(self, version: Optional[str] = None) -> List[str]:
        """List every problem of the wheel and the source package.

        Args:
            version (Optional[str]): Version the wheel must hold, any when ``None``.

        Returns:
            List[str]: The problems, empty when there is none.
        """
        wheel = self.wheel()
        sdist = self.sdist()
        archives = [(wheel, self.headers(wheel)), (sdist, self.headers(sdist))]
        found: List[str] = []
        for key, expected in (
            ("Name", self.NAME),
            ("License-Expression", self.LICENCE),
            ("Requires-Python", self.REQUIRES_PYTHON),
        ):
            for path, headers in archives:
                found.extend(self._field(path.name, headers, key, expected))
        for path, headers in archives:
            found.extend(self._urls(path.name, headers))
        for path, _ in archives:
            found.extend(self._licence_file(path))
        script = next((entry.target for entry in self.scripts() if entry.name == self.SCRIPT_NAME), None)
        if script != self.SCRIPT_TARGET:
            found.append(
                f"{wheel.name}: the console script {self.SCRIPT_NAME} is {script!r}, not {self.SCRIPT_TARGET!r}."
            )
        wheel_version = self._first(archives[0][1], "Version")
        sdist_version = self._first(archives[1][1], "Version")
        if sdist_version != wheel_version:
            found.append(f"{sdist.name}: Version is {sdist_version!r}, not {wheel_version!r}.")
        if version is not None and wheel_version != version:
            found.append(f"{wheel.name}: Version is {wheel_version!r}, not {version!r}.")
        self.logger.info("Found %d problems in %s.", len(found), self.folder)
        return found

    @staticmethod
    def main() -> int:
        """Check the files of the distribution folder and report on the standard output.

        Returns:
            int: ``1`` when there is any problem, ``0`` otherwise.

        Notes:
            - ``HSCAFFOLD_DIST`` names the folder, ``dist`` by default.
            - ``HSCAFFOLD_RELEASE_TAG``, when not empty, gives the version the wheel must hold, a leading ``v``
              stripped.
            - When ``GITHUB_OUTPUT`` names a file, ``version=<wheel version>`` is appended to it.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        check = DistributionMetadata(Path(os.environ.get("HSCAFFOLD_DIST", "dist")))
        tag = os.environ.get("HSCAFFOLD_RELEASE_TAG", "")
        expected = (tag[1:] if tag.startswith("v") else tag) or None
        problems = check.problems(expected)
        for problem in problems:
            sys.stdout.write(problem + "\n")
        output = os.environ.get("GITHUB_OUTPUT")
        if output:
            with open(output, "a", encoding="utf-8") as handle:
                handle.write(f"version={check.version()}\n")
        return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(DistributionMetadata.main())
