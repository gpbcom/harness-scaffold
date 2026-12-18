from __future__ import annotations

# Standard library imports
import importlib.metadata
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Type, Union

# Third-party imports
from cx_Freeze import Executable, setup

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack


class FreezeSetup:
    """cx_Freeze set-up that freezes ``hscaffold`` into a build that needs no Python.

    Attributes:
        BUILD_FOLDER (str): Build folder, relative to the repository root.
        PACKAGES (Tuple[str, ...]): Packages frozen whole, found by name rather than by following the imports.
        PACKS (Tuple[Type[LanguagePack], ...]): The shipped packs whose grammar modules are frozen too.
        DISTRIBUTION (str): Name of the distribution whose metadata is frozen.
        root (Path): Repository root.
        logger (Logger): Logger of the set-up.

    Notes:
        - Run it from the repository root after ``uv sync --locked --group freeze --no-editable``.
        - The whole ``hscaffold`` package is included, since registry targets and Typer load modules dynamically.
        - ``PACKAGES`` also lists every package ``conf/logger.yaml`` names only as text (its ``()`` factories and
          handler classes), which the freezer cannot find by following the imports.
        - ``frozen_packages()`` adds the module of every grammar a shipped pack's ``tree_languages()`` names, which
          ``import_module`` loads by text and the freezer cannot find, so that the ``structure`` enforcers run frozen.
        - The dist-info is added through ``include_files``, so that ``importlib.metadata`` works when frozen.
    """

    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    PACKAGES: ClassVar[Tuple[str, ...]] = ("hscaffold", "colorlog", "logging")
    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]] = (PythonPack, TypeScriptPack)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the set-up.

        Args:
            root (Optional[Path]): Repository root, found from this file when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root if root is not None else Path(__file__).resolve().parents[2]
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _metadata(self) -> List[Tuple[str, str]]:
        """Find the dist-info folder of the distribution.

        Returns:
            List[Tuple[str, str]]: The source and the target of the dist-info folder.
        """
        distribution = importlib.metadata.distribution(self.DISTRIBUTION)
        files = distribution.files or []
        names = sorted({file.parts[0] for file in files if file.parts[0].endswith(".dist-info")})
        folder = Path(str(distribution.locate_file(""))) / names[0]
        self.logger.debug("Found the dist-info at %s.", folder)
        return [(str(folder), f"lib/{folder.name}")]

    def _options(self) -> Dict[str, Union[str, bool, List[str], List[Tuple[str, str]]]]:
        """Build the ``build_exe`` options.

        Returns:
            Dict[str, Union[str, bool, List[str], List[Tuple[str, str]]]]: The options of cx_Freeze.
        """
        return {
            "build_exe": str(self.root / self.BUILD_FOLDER),
            "packages": self.frozen_packages(),
            "include_files": self._metadata(),
            "silent": True,
        }

    def _executables(self) -> List[Executable]:
        """Build the two executables.

        Returns:
            List[Executable]: The program ``hscaffold`` and the registry listing program.
        """
        folder = self.root / "packaging" / "freeze"
        return [
            Executable(str(folder / "hscaffold_entry.py"), target_name="hscaffold"),
            Executable(str(folder / "registry_listing_entry.py"), target_name="hscaffold-registry-listing"),
        ]

    ############################
    # Publicly Exposed Methods #
    ############################

    def frozen_packages(self) -> List[str]:
        """List the packages to freeze whole: ``PACKAGES`` and the grammar modules the shipped packs name.

        Returns:
            List[str]: The package names, without duplicates, in order.
        """
        names = list(self.PACKAGES)
        for pack in self.PACKS:
            for language in pack().tree_languages():
                name = language.module.split(".")[0]
                if name not in names:
                    names.append(name)
        self.logger.debug("Freezing the packages %s.", names)
        return names

    def freeze(self) -> None:
        """Freeze the programs into the build folder.

        Notes:
            - cx_Freeze's errors propagate.
        """
        self.logger.info("Freezing into %s on %s.", self.BUILD_FOLDER, sys.platform)
        setup(
            name=self.DISTRIBUTION,
            version="0",
            executables=self._executables(),
            options={"build_exe": self._options()},
            script_args=["build_exe"],
        )
        self.logger.info("Froze into %s.", self.BUILD_FOLDER)


if __name__ == "__main__":
    FreezeSetup().freeze()
