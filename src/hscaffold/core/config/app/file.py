from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
import hscaffold
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable


class AppConfigFile:
    """The one configuration file shipped with the engine, and the place of its templates.

    Attributes:
        FOLDER (ClassVar[str]): The name of the folder of the file, below the package.
        FILE_NAME (ClassVar[str]): The name of the file.
        TEMPLATES_FOLDER (ClassVar[str]): The name of the folder of the templates, beside the file.
        EXTENSION_FOLDER (ClassVar[str]): The folder of the packs and adapters, below the package.
        DOCUMENTS (ClassVar[Dict[Tuple[Path, int, int], JsonValue]]): The documents parsed in this process, by path,
            time of the last change in nanoseconds and size in bytes.
        path (Path): The file to read.
        logger (Logger): The logger of the file.
        cache (Dict[str, JsonValue]): The document, once parsed.

    Notes:
        - The file is read once per instance, on the first section asked for.
        - Instances share the parsed document of a file that has not changed, as parsing the shipped file is slow.
        - **The values are shared, so a caller never changes one in place.**
        - **No value of the file is logged**, only paths and keys.
    """

    FOLDER: ClassVar[str] = "conf"
    FILE_NAME: ClassVar[str] = "app.yaml"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    EXTENSION_FOLDER: ClassVar[str] = "extension"
    DOCUMENTS: ClassVar[Dict[Tuple[Path, int, int], JsonValue]] = {}

    def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the file.

        Args:
            path (Optional[Path]): The file to read, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.path = path if path else Path(hscaffold.__file__).resolve().parent / self.FOLDER / self.FILE_NAME
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Dict[str, JsonValue] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _document(self) -> JsonValue:
        """Give the parsed file, parsing it only when no instance has parsed it since its last change.

        Returns:
            JsonValue: The parsed document.

        Raises:
            SEAppConfigUnreadable: If the file is missing, cannot be read or is not YAML.
        """
        if "document" in self.cache:
            return self.cache["document"]
        self.logger.debug("Reading %s.", self.path)
        try:
            status = self.path.stat()
            key = (self.path, status.st_mtime_ns, status.st_size)
            if key not in self.DOCUMENTS:
                loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
                self.DOCUMENTS[key] = yaml.load(self.path.read_text(encoding="utf-8"), Loader=loader)
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", self.path, type(error).__name__)
            raise SEAppConfigUnreadable(
                f"Cannot read {self.path}.",
                "Check that it is a YAML file in UTF-8 that you may read.",
            ) from error
        self.cache["document"] = self.DOCUMENTS[key]
        return self.cache["document"]

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, *keys: str) -> Optional[JsonValue]:
        """Give the value under the keys, or nothing.

        Args:
            *keys (str): The keys to follow, in order.

        Returns:
            Optional[JsonValue]: The value, or ``None`` when a key is not found.

        Raises:
            SEAppConfigUnreadable: If the file is missing, cannot be read or is not YAML.
        """
        node = self._document()
        for key in keys:
            if not isinstance(node, dict) or key not in node:
                self.logger.debug("No section under %s.", " / ".join(keys))
                return None
            node = node[key]
        return node

    def section(self, *keys: str) -> JsonValue:
        """Give the value under the keys.

        Args:
            *keys (str): The keys to follow, in order.

        Returns:
            JsonValue: The value under the keys.

        Raises:
            SEAppConfigUnreadable: If the file is missing, cannot be read or is not YAML.
            SEAppConfigSectionMissing: If a key is not found.
        """
        node = self._document()
        for key in keys:
            if not isinstance(node, dict) or key not in node:
                self.logger.error("No section under %s in %s.", " / ".join(keys), self.path)
                raise SEAppConfigSectionMissing(
                    f"No section under {' / '.join(keys)} in {self.path}.",
                    "Add the section to app.yaml, or ask for one it holds.",
                )
            node = node[key]
        return node

    def templates(self, *owner: str) -> Path:
        """Give the folder of the templates of an owner, beside the file read.

        Args:
            *owner (str): The folder names of the owner, such as ``pack`` and ``python``.

        Returns:
            Path: The folder ``templates/<owner...>`` beside the file.
        """
        return self.path.parent.joinpath(self.TEMPLATES_FOLDER, *owner)

    def owner_of(self, module: Path) -> Tuple[str, ...]:
        """Give the folders below the extension folder of a module of a shipped pack or adapter.

        Args:
            module (Path): The file of the module.

        Returns:
            Tuple[str, ...]: The folder names, such as ``("pack", "python")``, empty for a module outside the engine.
        """
        extension = Path(hscaffold.__file__).resolve().parent / self.EXTENSION_FOLDER
        try:
            parts = module.resolve().parent.relative_to(extension).parts
        except ValueError:
            self.logger.debug("The module %s is outside the engine.", module)
            return ()
        return tuple(parts)

    def templates_of(self, module: Path) -> Path:
        """Give the folder of the templates of a pack or adapter.

        Args:
            module (Path): The file of the module of the pack or adapter.

        Returns:
            Path: The folder in ``conf`` for a shipped one, else the folder ``templates`` beside the module.
        """
        owner = self.owner_of(module)
        self.logger.debug("Finding the templates of %s.", module)
        if owner:
            return self.templates(*owner)
        return module.parent / self.TEMPLATES_FOLDER
