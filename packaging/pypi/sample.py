from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional


class SamplePack:
    """Writer of the source of a throw-away third-party language pack.

    Attributes:
        DISTRIBUTION (str): Name of the pack's distribution.
        MODULE (str): Name of the pack's Python package.
        VERSION (str): Version of the pack.
        GROUP (str): Entry-point group the registry reads for language packs.
        PACK (str): Name under which the pack declares its entry point.
        TARGET (str): Target of the entry point.
        REQUIRES_PYTHON (str): Python versions the pack accepts.
        BUILD_REQUIRES (str): Requirement of the build back end.
        BUILD_BACKEND (str): Name of the build back end.
        FOLDER_VARIABLE (str): Environment variable that names the folder to write.
        DEFAULT_FOLDER (str): Folder written when the variable is not set, relative to the working folder.
        folder (Path): Folder the pack is written into.
        logger (Logger): Logger of the writer.

    Notes:
        - The workflow installs the pack beside the tool to check that the registry finds it.
        - It is written at run time, so that no second Python project is committed in the repository.
        - The folder is named ``packaging``, so this file is loaded by path and never imported as a package.
    """

    DISTRIBUTION: ClassVar[str] = "hscaffold-sample-pack"
    MODULE: ClassVar[str] = "hscaffold_sample_pack"
    VERSION: ClassVar[str] = "0.0.1"
    GROUP: ClassVar[str] = "hscaffold.language_packs"
    PACK: ClassVar[str] = "throwaway"
    TARGET: ClassVar[str] = "hscaffold_sample_pack:SamplePack"
    REQUIRES_PYTHON: ClassVar[str] = ">=3.11"
    BUILD_REQUIRES: ClassVar[str] = "uv_build>=0.12,<0.13"
    BUILD_BACKEND: ClassVar[str] = "uv_build"
    FOLDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_SAMPLE_FOLDER"
    DEFAULT_FOLDER: ClassVar[str] = "build/sample-pack"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            folder (Path): Folder to write the pack into.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def pyproject(self) -> str:
        """Render the ``pyproject.toml`` of the pack.

        Returns:
            str: The TOML text, ending with one newline.
        """
        return (
            "[project]\n"
            f'name = "{self.DISTRIBUTION}"\n'
            f'version = "{self.VERSION}"\n'
            f'requires-python = "{self.REQUIRES_PYTHON}"\n'
            "\n"
            f'[project.entry-points."{self.GROUP}"]\n'
            f'{self.PACK} = "{self.TARGET}"\n'
            "\n"
            "[build-system]\n"
            f'requires = ["{self.BUILD_REQUIRES}"]\n'
            f'build-backend = "{self.BUILD_BACKEND}"\n'
        )

    def write(self) -> Path:
        """Write the pack's source into the folder.

        Returns:
            Path: The folder written.

        Notes:
            - Writing twice leaves the same bytes.
        """
        package = self.folder / "src" / self.MODULE
        package.mkdir(parents=True, exist_ok=True)
        project_file = self.folder / "pyproject.toml"
        project_file.write_text(self.pyproject(), encoding="utf-8")
        self.logger.debug("Wrote %s.", project_file)
        init_file = package / "__init__.py"
        init_file.write_text("", encoding="utf-8")
        self.logger.debug("Wrote %s.", init_file)
        self.logger.info("Wrote the sample pack into %s.", self.folder)
        return self.folder

    @staticmethod
    def main() -> int:
        """Write the sample pack and print its folder.

        Returns:
            int: The exit code, always ``0``.

        Notes:
            - The logs go to the standard error, so the standard output holds the folder alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        folder = Path(os.environ.get(SamplePack.FOLDER_VARIABLE, SamplePack.DEFAULT_FOLDER))
        written = SamplePack(folder).write()
        sys.stdout.write(str(written.absolute()) + "\n")
        return 0


if __name__ == "__main__":
    sys.exit(SamplePack.main())
