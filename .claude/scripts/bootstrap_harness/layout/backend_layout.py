from __future__ import annotations

# Standard library imports
import tomllib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple


class BackendLayout:
    """Where the back end's services and Python packages are, in the layout D576.

    Attributes:
        BACKEND (str): The folder of the back end.
        LIBRARY_FOLDERS (FrozenSet[str]): The folders of ``backend/`` that are no service.
        SERVICE_MARKER (str): The file that makes a folder of ``backend/`` a service.
        MANIFEST (str): The manifest of a Python package.
        PACKAGE_GLOBS (Tuple[str, ...]): The Python package folders that are no service: the shared models, the shared
            libraries, the plugins and the plugin SDK.
        SERVICE_AREA (str): The regular expression of a service folder in a text.
        root (Path): The tree read.
        logger (Logger): Logger instance.

    Notes:
        - **A service is ``backend/<name>/`` holding a ``Dockerfile``**, ``models`` and ``shared`` left out (D576).
        - The text methods (``is_service_folder``, ``service_of``) read a path alone, for the areas a ticket or a plan
          names before the folder exists; the disk methods read the tree.
        - The class is silent, because it runs for every path a command reads.
    """

    BACKEND: ClassVar[str] = "backend"
    LIBRARY_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"models", "shared"})
    SERVICE_MARKER: ClassVar[str] = "Dockerfile"
    MANIFEST: ClassVar[str] = "pyproject.toml"
    PACKAGE_GLOBS: ClassVar[Tuple[str, ...]] = ("backend/models", "backend/shared/*", "plugins/*", "sdk")
    SERVICE_AREA: ClassVar[str] = r"backend/(?!(?:models|shared)(?![\w-]))[\w-]+(?!\.\w)"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reading of one tree.

        Args:
            root (Path): The root of the tree.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _visible(self, name: str) -> bool:
        """Tell whether a folder name is neither hidden nor a ``_`` template.

        Args:
            name (str): The name of a folder.

        Returns:
            bool: ``True`` when the folder is neither hidden nor a template.
        """
        return bool(name) and not name.startswith((".", "_"))

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_service_folder(self, folder: str) -> bool:
        """Tell whether a folder, read as text, is a service folder.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            bool: True for ``backend/<name>`` that is no library folder.
        """
        parts = folder.strip("/").split("/")
        found = (
            len(parts) == 2
            and parts[0] == self.BACKEND
            and parts[1] not in self.LIBRARY_FOLDERS
            and self._visible(parts[1])
            and "." not in parts[1]
        )
        self.logger.debug("%s is a service folder: %s.", folder, found)
        return found

    def service_of(self, path: str) -> Optional[str]:
        """Return the service folder a path, read as text, sits in.

        Args:
            path (str): A file or a folder, relative to the root.

        Returns:
            Optional[str]: ``backend/<name>``, or None outside every service.
        """
        parts = path.strip("/").split("/")
        folder = "/".join(parts[:2])
        service = folder if len(parts) >= 2 and self.is_service_folder(folder) else None
        self.logger.debug("%s sits in the service %s.", path, service)
        return service

    def service_folders(self) -> List[str]:
        """Return the service folders of the tree.

        Returns:
            List[str]: The folders relative to the root, sorted.

        Notes:
            A folder of ``backend/`` counts only when it holds a ``Dockerfile``.
        """
        backend = self.root / self.BACKEND
        if not backend.is_dir():
            self.logger.debug("The tree has no %s folder.", self.BACKEND)
            return []
        found = sorted(
            f"{self.BACKEND}/{p.name}"
            for p in backend.iterdir()
            if p.is_dir() and self.is_service_folder(f"{self.BACKEND}/{p.name}") and (p / self.SERVICE_MARKER).is_file()
        )
        self.logger.debug("Found %d service folders.", len(found))
        return found

    def package_folders(self) -> List[str]:
        """Return every Python package folder of the tree: the shared models, the libraries, the services, the plugins.

        Returns:
            List[str]: The folders relative to the root, sorted.
        """
        found = {p.relative_to(self.root).as_posix() for pattern in self.PACKAGE_GLOBS for p in self.root.glob(pattern)}
        folders = sorted({folder for folder in found if (self.root / folder).is_dir()} | set(self.service_folders()))
        self.logger.debug("Found %d package folders.", len(folders))
        return folders

    def package_of(self, path: str) -> Optional[str]:
        """Return the Python package folder a path, read as text, belongs to.

        Args:
            path (str): A file, relative to the root.

        Returns:
            Optional[str]: The package folder, or None outside every package.
        """
        parts = path.split("/")
        for pattern in self.PACKAGE_GLOBS:
            depth = pattern.count("/") + 1
            if len(parts) > depth and Path("/".join(parts[:depth])).match(pattern):
                self.logger.debug("%s belongs to the package %s.", path, "/".join(parts[:depth]))
                return "/".join(parts[:depth])
        service = self.service_of(path)
        package = service if service and len(parts) > service.count("/") + 1 else None
        self.logger.debug("%s belongs to the package %s.", path, package)
        return package

    def distributions(self) -> Dict[str, str]:
        """Return the folder of each workspace distribution, by its normalised name.

        Returns:
            Dict[str, str]: ``erp-context`` to ``backend/shared/context``, ``platform`` to its service folder.

        Notes:
            A package without a readable manifest, or whose manifest names no project, is left out.
        """
        found: Dict[str, str] = {}
        for folder in self.package_folders():
            manifest = self.root / folder / self.MANIFEST
            if not manifest.is_file():
                continue
            try:
                with manifest.open("rb") as handle:
                    project = tomllib.load(handle).get("project", {})
            except (OSError, tomllib.TOMLDecodeError):
                self.logger.debug("The manifest of %s cannot be read.", folder)
                continue
            name = str(project.get("name", "")).strip().lower().replace("_", "-")
            if name:
                found[name] = folder
        return found
