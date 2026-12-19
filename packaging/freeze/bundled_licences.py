from __future__ import annotations

# Standard library imports
import re
import shutil
from importlib.metadata import Distribution, PackageNotFoundError, distribution
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup


class BundledLicences:
    """Script that writes the licences of the bundled libraries into the frozen build.

    Attributes:
        DISTRIBUTION (ClassVar[str]): Name of the distribution whose runtime closure is bundled.
        BUILD_FOLDER (ClassVar[str]): Folder of the frozen build, relative to the root.
        LICENCE_FOLDER (ClassVar[str]): Folder of the build that holds one folder per bundled distribution.
        NOTICE_NAME (ClassVar[str]): Name of the file written for a distribution with no licence file.
        COPYLEFT_PATTERN (ClassVar[str]): Regular expression matching GPL, LGPL, AGPL and SSPL licences.
        FILE_PREFIXES (ClassVar[Tuple[str, ...]]): Lower-case prefixes of the names of licence files.
        root (Path): Repository root.
        distribution (str): Name of the distribution whose closure is bundled.
        logger (Logger): Logger of the script.

    Notes:
        - It uses ``importlib.metadata`` only, and never imports the PyPI library ``packaging``, which the
          repository's ``packaging/`` folder would shadow.
        - The folder is named ``packaging``, so it is never imported as a package.
    """

    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    LICENCE_FOLDER: ClassVar[str] = "licences"
    NOTICE_NAME: ClassVar[str] = "NOTICE"
    COPYLEFT_PATTERN: ClassVar[str] = (
        r"(?i)(?<![a-z])(a|l)?gpl|sspl"
        r"|gnu\s+(general|lesser|affero)\s+(general\s+)?public\s+licen[cs]e"
    )
    FILE_PREFIXES: ClassVar[Tuple[str, ...]] = ("license", "licence", "copying", "notice")
    NAME_PATTERN: ClassVar[str] = r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)"
    EXTRA_PATTERN: ClassVar[str] = r"extra\s*=="

    def __init__(
        self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the script.

        Args:
            root (Optional[Path]): Repository root, two folders above this file when ``None``.
            distribution (Optional[str]): Distribution to bundle, ``DISTRIBUTION`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root if root is not None else Path(__file__).resolve().parents[2]
        self.distribution = distribution if distribution is not None else self.DISTRIBUTION
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalise(self, name: str) -> str:
        """Normalise a distribution name.

        Args:
            name (str): Name to normalise.

        Returns:
            str: The name in lower case, with runs of ``-``, ``_`` and ``.`` turned into one ``-``.
        """
        return re.sub(r"[-_.]+", "-", name).lower()

    def _find(self, name: str) -> Optional[Distribution]:
        """Find one installed distribution.

        Args:
            name (str): Name of the distribution.

        Returns:
            Optional[Distribution]: The distribution, or ``None`` when it is not installed.
        """
        try:
            return distribution(name)
        except PackageNotFoundError:
            self.logger.debug("Skipped %s, which is not installed.", name)
            return None

    def _requirements(self, name: str) -> List[str]:
        """List the runtime requirements of one installed distribution.

        Args:
            name (str): Name of the distribution.

        Returns:
            List[str]: The normalised names of its requirements that hold no ``extra`` marker.
        """
        found = self._find(name)
        if found is None:
            return []
        names: List[str] = []
        for line in found.requires or []:
            if re.search(self.EXTRA_PATTERN, line.partition(";")[2]):
                continue
            matched = re.match(self.NAME_PATTERN, line)
            if matched:
                names.append(self._normalise(matched.group(1)))
        return names

    def _info_folder(self, found: Distribution) -> Optional[Path]:
        """Find the dist-info folder of one distribution.

        Args:
            found (Distribution): The distribution.

        Returns:
            Optional[Path]: The folder, or ``None`` when it is not on disk.
        """
        site = Path(str(found.locate_file("")))
        wanted = self._normalise(found.metadata["Name"])
        for folder in sorted(site.glob("*.dist-info")):
            if self._normalise(folder.name[: -len(".dist-info")].rsplit("-", 1)[0]) == wanted:
                return folder
        return None

    def _problems(self, names: List[str]) -> List[str]:
        """List what stops the build for the given distributions.

        Args:
            names (List[str]): Names of the bundled distributions.

        Returns:
            List[str]: One line per copyleft distribution or distribution with neither file nor licence.
        """
        problems: List[str] = []
        for name in names:
            found = distribution(name)
            licence = self.licence(name)
            if re.search(self.COPYLEFT_PATTERN, licence):
                problems.append(f"{name} {found.version} is copyleft: {licence}.")
            elif not licence and not self.files(name):
                problems.append(f"{name} {found.version} has no licence file and declares no licence.")
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def distributions(self) -> List[str]:
        """List the installed runtime closure of the distribution.

        Returns:
            List[str]: The sorted, normalised names of the distributions it requires, transitively.
        """
        own = self._normalise(self.distribution)
        seen: Set[str] = set()
        pending = self._requirements(self.distribution)
        while pending:
            name = pending.pop()
            if name in seen or name == own or self._find(name) is None:
                continue
            seen.add(name)
            pending.extend(self._requirements(name))
        self.logger.debug("Found %d bundled distributions.", len(seen))
        return sorted(seen)

    def licence(self, name: str) -> str:
        """Read the licence one installed distribution declares.

        Args:
            name (str): Name of the distribution.

        Returns:
            str: Its licence expression, else the first line of its licence, else its licence classifiers joined
                with ``"; "``, or an empty string when it declares none.
        """
        found = distribution(name)
        expression = "".join(found.metadata.get_all("License-Expression") or []).strip()
        if expression:
            return expression
        lines = "\n".join(found.metadata.get_all("License") or []).strip().splitlines()
        if lines and lines[0].strip():
            return lines[0].strip()
        classifiers = [item for item in found.metadata.get_all("Classifier") or [] if item.startswith("License ::")]
        return "; ".join(classifiers).strip()

    def copyleft(self) -> List[str]:
        """List the bundled distributions under a copyleft licence.

        Returns:
            List[str]: The sorted names of the distributions whose licence matches ``COPYLEFT_PATTERN``.
        """
        names = [name for name in self.distributions() if re.search(self.COPYLEFT_PATTERN, self.licence(name))]
        if names:
            self.logger.warning("Found %d copyleft distributions.", len(names))
        return sorted(names)

    def files(self, name: str) -> List[Path]:
        """List the licence files of one installed distribution.

        Args:
            name (str): Name of the distribution.

        Returns:
            List[Path]: The absolute paths of its declared licence files, else of the files of its dist-info
                that look like licences, sorted by file name.
        """
        found = distribution(name)
        folder = self._info_folder(found)
        if folder is None:
            return []
        paths: List[Path] = []
        for declared in found.metadata.get_all("License-File") or []:
            for candidate in (folder / declared, folder / "licenses" / declared):
                if candidate.is_file():
                    paths.append(candidate.resolve())
                    break
        if not paths:
            paths = [
                item.resolve()
                for item in folder.iterdir()
                if item.is_file() and item.name.lower().startswith(self.FILE_PREFIXES)
            ]
        return sorted(paths, key=lambda path: path.name)

    def write(self, target: Optional[Path] = None) -> List[Path]:
        """Write the licences into the frozen build.

        Args:
            target (Optional[Path]): Folder of the build, ``root / BUILD_FOLDER`` when ``None``.

        Returns:
            List[Path]: The sorted paths written.

        Raises:
            FileNotFoundError: When the root holds no ``LICENSE`` or the target does not exist.
            ValueError: When a distribution is copyleft, or has neither a licence file nor a declared licence.
        """
        target = target if target is not None else self.root / self.BUILD_FOLDER
        source = self.root / "LICENSE"
        if not source.is_file():
            self.logger.error("The licence %s does not exist.", source)
            raise FileNotFoundError(f"The licence {source} does not exist.")
        if not target.is_dir():
            self.logger.error("The build folder %s does not exist.", target)
            raise FileNotFoundError(f"The build folder {target} does not exist.")
        names = self.distributions()
        problems = self._problems(names)
        if problems:
            self.logger.error("Refused the bundled libraries: %s", " ".join(problems))
            raise ValueError("Refused the bundled libraries. " + " ".join(problems))
        written: List[Path] = [target / "LICENSE"]
        shutil.copyfile(source, written[0])
        folder = target / self.LICENCE_FOLDER
        if folder.exists():
            shutil.rmtree(folder)
        for name in names:
            own = folder / name
            own.mkdir(parents=True)
            found = self.files(name)
            for path in found:
                shutil.copyfile(path, own / path.name)
                written.append(own / path.name)
            if not found:
                notice = own / self.NOTICE_NAME
                self.logger.warning("Wrote a notice for %s, which has no licence file.", name)
                notice.write_text(
                    f"{name} {distribution(name).version}\nLicence: {self.licence(name)}\n", encoding="utf-8"
                )
                written.append(notice)
        self.logger.debug("Wrote the licences of %d distributions.", len(names))
        return sorted(written)

    @staticmethod
    def main() -> None:
        """Write the licences into the frozen build of the repository.

        Notes:
            - The logs go to the standard error.
        """
        LogSetup(mask=SecretMask()).configure()
        script = BundledLicences()
        written = script.write()
        script.logger.info("Wrote %d licence files.", len(written))


if __name__ == "__main__":
    BundledLicences.main()
