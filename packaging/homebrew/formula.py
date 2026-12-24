from __future__ import annotations

# Standard library imports
import logging
import os
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from string import Template
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.packaging.homebrew.archive.archive import HomebrewArchive
from hscaffold.model.core.packaging.homebrew.archive.exception import SEInvalidHomebrewArchiveException


class HomebrewFormula:
    """Homebrew formula of one release, written from its ``SHA256SUMS`` file.

    Attributes:
        PROGRAM (str): Name of the program and of its archives.
        TEMPLATE_NAME (str): File name of the Ruby template, beside this file.
        FORMULA_NAME (str): File name of the formula written.
        FORMULA_FOLDER (str): Default folder of the formula, relative to the working folder.
        RELEASE_URL (str): Default base address of the archives, with a ``{version}`` placeholder.
        PLATFORMS (Dict[str, Tuple[str, str]]): For each platform, its Homebrew OS block and CPU block.
        LINE (re.Pattern[str]): Pattern of one line of ``SHA256SUMS``.
        version (str): Release version, stripped.
        sums (Path): Path of the ``SHA256SUMS`` file.
        base_url (str): Base address of the archives, without its trailing slash.
        template (Path): Path of the Ruby template.
        logger (Logger): Logger of the formula.

    Notes:
        - This file runs with the project (``uv run --locked --no-dev python packaging/homebrew/formula.py``), and is
          never imported as a package.
        - Running it again on the same inputs writes the same bytes.
    """

    PROGRAM: ClassVar[str] = "hscaffold"
    TEMPLATE_NAME: ClassVar[str] = "hscaffold.rb.template"
    FORMULA_NAME: ClassVar[str] = "hscaffold.rb"
    FORMULA_FOLDER: ClassVar[str] = "build/homebrew"
    RELEASE_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/download/v{version}"
    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {
        "macos-arm64": ("on_macos", "on_arm"),
        "macos-x86_64": ("on_macos", "on_intel"),
        "linux-arm64": ("on_linux", "on_arm"),
        "linux-x86_64": ("on_linux", "on_intel"),
    }
    LINE: ClassVar[re.Pattern[str]] = re.compile(r"^([0-9a-fA-F]{64}) [ *](\S.*)$")

    def __init__(
        self,
        version: str,
        sums: Path,
        base_url: Optional[str] = None,
        template: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the formula.

        Args:
            version (str): Release version.
            sums (Path): Path of the ``SHA256SUMS`` file.
            base_url (Optional[str]): Base address of the archives, ``RELEASE_URL`` when ``None``.
            template (Optional[Path]): Path of the template, the one beside this file when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.version = version.strip()
        self.sums = sums
        self.base_url = (base_url if base_url is not None else self.RELEASE_URL.format(version=self.version)).rstrip(
            "/"
        )
        self.template = template if template is not None else Path(__file__).resolve().parent / self.TEMPLATE_NAME
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def archives(self) -> List[HomebrewArchive]:
        """Read the archives of the version that ``SHA256SUMS`` lists.

        Returns:
            List[HomebrewArchive]: The archive of each listed platform, in ``PLATFORMS`` order.

        Raises:
            FileNotFoundError: When the sums file does not exist.
            ValueError: When the version is blank, a line is malformed or no archive of the version is listed.
            SEInvalidHomebrewArchiveException: When the version makes an archive name that is not a file name.
        """
        if not self.version:
            self.logger.error("The release version is blank.")
            raise ValueError("The release version is blank.")
        if not self.sums.is_file():
            self.logger.error("The sums file %s does not exist.", self.sums)
            raise FileNotFoundError(f"The sums file {self.sums} does not exist.")
        names: Dict[str, str] = {
            f"{self.PROGRAM}-{self.version}-{platform}.tar.gz": platform for platform in self.PLATFORMS
        }
        found: Dict[str, HomebrewArchive] = {}
        for number, line in enumerate(self.sums.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            match = self.LINE.match(line)
            if match is None:
                self.logger.error("Line %d of %s is not a checksum line.", number, self.sums)
                raise ValueError(f"Line {number} of {self.sums} is not a checksum line.")
            name = match.group(2)
            if name in names:
                found[names[name]] = HomebrewArchive(platform=names[name], name=name, sha256=match.group(1).lower())
            else:
                self.logger.debug("Ignoring %s.", name)
        if not found:
            self.logger.error("No archive of version %s is listed in %s.", self.version, self.sums)
            raise ValueError(f"No archive of version {self.version} is listed in {self.sums}.")
        return [found[platform] for platform in self.PLATFORMS if platform in found]

    def text(self) -> str:
        """Build the text of the formula.

        Returns:
            str: The formula, without a trailing newline.

        Raises:
            FileNotFoundError: When the template does not exist.
            ValueError: When ``archives`` refuses the sums file.
        """
        if not self.template.is_file():
            self.logger.error("The template %s does not exist.", self.template)
            raise FileNotFoundError(f"The template {self.template} does not exist.")
        found = {archive.platform: archive for archive in self.archives()}
        lines: List[str] = []
        for system in ("on_macos", "on_linux"):
            platforms = [name for name, (block, _) in self.PLATFORMS.items() if block == system and name in found]
            if not platforms:
                continue
            lines.append(f"  {system} do")
            for cpu in ("on_arm", "on_intel"):
                for name in platforms:
                    if self.PLATFORMS[name][1] != cpu:
                        continue
                    lines.append(f"    {cpu} do")
                    lines.append(f'      url "{self.base_url}/{found[name].name}"')
                    lines.append(f'      sha256 "{found[name].sha256}"')
                    lines.append("    end")
            lines.append("  end")
        content = self.template.read_text(encoding="utf-8")
        return Template(content).substitute(version=self.version, archives="\n".join(lines))

    def write(self, folder: Path) -> Path:
        """Write the formula in a folder.

        Args:
            folder (Path): Folder of the formula, created with its parents.

        Returns:
            Path: The path of the formula.

        Raises:
            FileNotFoundError: When ``text`` cannot find a file.
            ValueError: When ``text`` refuses the sums file.
        """
        content = self.text().rstrip("\n") + "\n"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / self.FORMULA_NAME
        with open(path, "w", encoding="utf-8", newline="\n") as output:
            output.write(content)
        self.logger.info("Wrote the formula %s.", path)
        return path

    @staticmethod
    def main() -> int:
        """Write the formula named by the environment.

        Returns:
            int: 0 when it is written, 1 when the sums or the template cannot be used, 2 when a variable is missing.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        version = os.environ.get("HSCAFFOLD_RELEASE_VERSION", "")
        if not version:
            sys.stdout.write("HSCAFFOLD_RELEASE_VERSION is not set.\n")
            return 2
        sums = os.environ.get("HSCAFFOLD_RELEASE_SUMS", "")
        if not sums:
            sys.stdout.write("HSCAFFOLD_RELEASE_SUMS is not set.\n")
            return 2
        formula = HomebrewFormula(version, Path(sums), os.environ.get("HSCAFFOLD_RELEASE_URL") or None)
        folder = Path(os.environ.get("HSCAFFOLD_FORMULA_FOLDER") or HomebrewFormula.FORMULA_FOLDER)
        try:
            path = formula.write(folder)
        except (ValueError, SEInvalidHomebrewArchiveException):
            sys.stdout.write("The sums file or the version is not valid.\n")
            return 1
        except FileNotFoundError:
            sys.stdout.write("The sums file or the template is missing.\n")
            return 1
        sys.stdout.write(f"{path}\n")
        return 0


if __name__ == "__main__":
    sys.exit(HomebrewFormula.main())
