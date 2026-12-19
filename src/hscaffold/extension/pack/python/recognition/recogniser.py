from __future__ import annotations

# Standard library imports
import tomllib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition


class PythonRecogniser:
    """Recognise the Python projects of a folder from their marker files, writing nothing.

    Attributes:
        MARKERS (ClassVar[Tuple[str, ...]]): The files that mark a Python project.
        SKIPPED (ClassVar[FrozenSet[str]]): The folder names never looked into, hidden folders too.
        LOCK_FILES (ClassVar[Dict[str, str]]): The package manager each lock file tells.
        TOOL_TABLES (ClassVar[Tuple[str, ...]]): The ``[tool.<name>]`` tables of ``pyproject.toml`` that tell a manager.
        PIPFILE (ClassVar[str]): The file that tells ``pipenv``.
        REQUIREMENTS (ClassVar[str]): The file that tells ``pip``.
        PYPROJECT (ClassVar[str]): The file whose tool tables are read.
        logger (Logger): Logger instance.
    """

    MARKERS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "setup.py", "requirements.txt", "Pipfile")
    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({"node_modules", "venv", "__pycache__"})
    LOCK_FILES: ClassVar[Dict[str, str]] = {
        "uv.lock": "uv",
        "poetry.lock": "poetry",
        "pdm.lock": "pdm",
        "Pipfile.lock": "pipenv",
    }
    TOOL_TABLES: ClassVar[Tuple[str, ...]] = ("uv", "poetry", "pdm")
    PIPFILE: ClassVar[str] = "Pipfile"
    REQUIREMENTS: ClassVar[str] = "requirements.txt"
    PYPROJECT: ClassVar[str] = "pyproject.toml"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the recogniser.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _has_marker(self, folder: Path) -> bool:
        """Tell whether a folder holds a marker file.

        Args:
            folder (Path): The folder to look in.

        Returns:
            bool: ``True`` when one marker is a file of the folder.
        """
        return any((folder / marker).is_file() for marker in self.MARKERS)

    def _owned_folders(self, folder: Path) -> List[Path]:
        """Find the project folders: the root, else the direct sub-folders that hold a marker.

        Args:
            folder (Path): The folder to look in.

        Returns:
            List[Path]: The project folders, sorted by name.
        """
        if self._has_marker(folder):
            self.logger.debug("%s holds a marker file.", folder)
            return [folder]
        children = sorted(child for child in folder.iterdir() if child.is_dir())
        owned = [
            child
            for child in children
            if child.name not in self.SKIPPED and not child.name.startswith(".") and self._has_marker(child)
        ]
        self.logger.debug("Found %d project sub-folders in %s.", len(owned), folder)
        return owned

    def _table_manager(self, folder: Path) -> Optional[str]:
        """Read the ``[tool.<name>]`` tables of the ``pyproject.toml`` of a folder.

        Args:
            folder (Path): The project folder.

        Returns:
            Optional[str]: The first manager whose table is there, ``None`` when none or the file is unusable.
        """
        path = folder / self.PYPROJECT
        if not path.is_file():
            return None
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.warning("Cannot read the %s of %s: %s.", self.PYPROJECT, folder, type(error).__name__)
            return None
        tool = data.get("tool")
        if not isinstance(tool, dict):
            return None
        for name in self.TOOL_TABLES:
            if name in tool:
                self.logger.debug("The %s of %s holds a %s table.", self.PYPROJECT, folder, name)
                return name
        return None

    def _folder_manager(self, folder: Path) -> Optional[str]:
        """Tell the package manager of one project folder.

        Args:
            folder (Path): The project folder.

        Returns:
            Optional[str]: A lock file's manager, else a tool table's, else ``pipenv`` or ``pip``, else ``None``.
        """
        for lock_file, manager in self.LOCK_FILES.items():
            if (folder / lock_file).is_file():
                self.logger.debug("%s holds %s.", folder, lock_file)
                return manager
        table = self._table_manager(folder)
        if table is not None:
            return table
        if (folder / self.PIPFILE).is_file():
            return "pipenv"
        if (folder / self.REQUIREMENTS).is_file():
            return "pip"
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        """Recognise Python projects in a folder, writing nothing.

        Args:
            folder (Path): The folder to look in.

        Returns:
            Optional[PackRecognition]: The owned folders and package manager, or ``None``.
        """
        if not folder.is_dir():
            self.logger.debug("%s is not a folder.", folder)
            return None
        owned = self._owned_folders(folder)
        if not owned:
            return None
        manager: Optional[str] = None
        for project in owned:
            manager = self._folder_manager(project)
            if manager is not None:
                break
        names = ["."] if owned == [folder] else [project.name for project in owned]
        self.logger.info("Recognised %d Python folders in %s.", len(names), folder)
        return PackRecognition(folders=names, package_manager=manager)
