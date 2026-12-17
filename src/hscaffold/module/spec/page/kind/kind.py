from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.spec.kind.exception import SEInvalidSpecKindException
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.exception import SESpecKindCatalogUnreadable, SESpecKindUnknown


class SpecKindCatalog:
    """The catalogue of the kinds of page, read from a ``kinds.yaml``.

    Attributes:
        CATALOG_FILE (ClassVar[str]): The name of the file that lists the kinds.
        LIST_KEY (ClassVar[str]): The key of the list of entries.
        folder (Path): The folder of ``kinds.yaml``.
        logger (Logger): The logger of the catalogue.
    """

    CATALOG_FILE: ClassVar[str] = "kinds.yaml"
    LIST_KEY: ClassVar[str] = "kinds"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of a catalogue of kinds.

        Args:
            folder (Optional[Path]): The folder of ``kinds.yaml``, the one of this file by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder if folder else Path(__file__).resolve().parent

    ############################
    # Internal Helpers Methods #
    ############################

    def _items(self) -> List[JsonValue]:
        """Read the raw entries of ``kinds.yaml``.

        Returns:
            List[JsonValue]: The list held under ``kinds``.

        Raises:
            SESpecKindCatalogUnreadable: If the file is missing, unreadable, not YAML or not a mapping with a list.
        """
        path = self.folder / self.CATALOG_FILE
        self.logger.debug("Reading the kind catalogue %s.", path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The kind catalogue %s cannot be read: %s", path, type(error).__name__)
            raise SESpecKindCatalogUnreadable(
                f"{path} cannot be read.",
                "Restore the file as UTF-8 text.",
            ) from error
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("The kind catalogue %s is not YAML: %s", path, type(error).__name__)
            raise SESpecKindCatalogUnreadable(
                f"{path} is not valid YAML.",
                "Fix the YAML syntax of the file.",
            ) from error
        items = data.get(self.LIST_KEY) if isinstance(data, dict) else None
        if not isinstance(items, list):
            self.logger.error("The kind catalogue %s holds no list under %s.", path, self.LIST_KEY)
            raise SESpecKindCatalogUnreadable(
                f"{path} is not a mapping with a list under {self.LIST_KEY}.",
                f"Write the file as a mapping with the key {self.LIST_KEY} holding a list.",
            )
        return items

    def _entry(self, item: JsonValue) -> SpecKind:
        """Validate one raw entry.

        Args:
            item (JsonValue): The raw entry.

        Returns:
            SpecKind: The validated entry.

        Raises:
            SESpecKindCatalogUnreadable: If the model refuses the entry.
        """
        try:
            return SpecKind.model_validate(item)
        except (SEInvalidSpecKindException, ValidationError, ValueError) as error:
            self.logger.error("An entry of the kind catalogue is refused: %s", type(error).__name__)
            raise SESpecKindCatalogUnreadable(
                f"{self.folder / self.CATALOG_FILE} holds an entry that is refused: {error}",
                "Fix the entry.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def kinds(self) -> List[SpecKind]:
        """Read the kinds of ``kinds.yaml``.

        Returns:
            List[SpecKind]: The validated kinds, in file order.

        Raises:
            SESpecKindCatalogUnreadable: If the file is unreadable or invalid, or two entries share a code or a prefix.
        """
        kinds = [self._entry(item) for item in self._items()]
        codes: Set[str] = set()
        prefixes: Set[str] = set()
        for kind in kinds:
            if kind.code in codes:
                self.logger.error("The kind catalogue %s holds the code %s twice.", self.folder, kind.code)
                raise SESpecKindCatalogUnreadable(
                    f"{self.folder / self.CATALOG_FILE} holds the code {kind.code} twice.",
                    "Give each kind its own code.",
                )
            if kind.prefix in prefixes:
                self.logger.error("The kind catalogue %s holds the prefix %s twice.", self.folder, kind.prefix)
                raise SESpecKindCatalogUnreadable(
                    f"{self.folder / self.CATALOG_FILE} holds the prefix {kind.prefix} twice.",
                    "Give each kind its own prefix.",
                )
            codes.add(kind.code)
            prefixes.add(kind.prefix)
        self.logger.info("Read %d kinds from %s.", len(kinds), self.folder)
        return kinds

    def find(self, code: str) -> SpecKind:
        """Find the kind of a code.

        Args:
            code (str): The code, which is stripped and lower-cased.

        Returns:
            SpecKind: The kind of that code.

        Raises:
            SESpecKindUnknown: If no kind has that code.
            SESpecKindCatalogUnreadable: If the catalogue is unreadable or invalid.
        """
        wanted = code.strip().lower()
        kinds = self.kinds()
        for kind in kinds:
            if kind.code == wanted:
                self.logger.debug("Found the kind %s.", wanted)
                return kind
        known = ", ".join(kind.code for kind in kinds)
        self.logger.error("The kind %r is not in the catalogue.", wanted)
        raise SESpecKindUnknown(
            f"The kind {wanted!r} is unknown, the kinds are {known}.",
            "Use one of the known kinds.",
        )
