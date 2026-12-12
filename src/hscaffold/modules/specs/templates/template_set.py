from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.models.managed.templates.template import Template
from hscaffold.models.specs.spec_templates.exceptions import SEInvalidSpecTemplateException
from hscaffold.models.specs.spec_templates.spec_template import SpecTemplate
from hscaffold.modules.specs.exceptions import SESpecTemplateSetUnreadable


class SpecTemplateSet:
    """The specification templates shipped with the tool, read from a ``templates.yaml``.

    Attributes:
        CATALOG_FILE (ClassVar[str]): The name of the file that lists the templates.
        LIST_KEY (ClassVar[str]): The key of the list of entries.
        folder (Path): The folder of ``templates.yaml`` and of the template files.
        logger (Logger): The logger of the set.

    Notes:
        - **No template text is logged**, only paths and IDs.
    """

    CATALOG_FILE: ClassVar[str] = "templates.yaml"
    LIST_KEY: ClassVar[str] = "templates"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of a template set.

        Args:
            folder (Optional[Path]): The folder of ``templates.yaml``, the one of this file by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder if folder else Path(__file__).resolve().parent

    ############################
    # Internal Helpers Methods #
    ############################

    def _items(self) -> List[JsonValue]:
        """Read the raw entries of ``templates.yaml``.

        Returns:
            List[JsonValue]: The list held under ``templates``.

        Raises:
            SESpecTemplateSetUnreadable: If the file is missing, unreadable, not YAML or not a mapping with a list.
        """
        path = self.folder / self.CATALOG_FILE
        self.logger.debug("Reading the template set %s.", path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The template set %s cannot be read: %s", path, type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{path} cannot be read.",
                "Restore the file as UTF-8 text.",
            ) from error
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("The template set %s is not YAML: %s", path, type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{path} is not valid YAML.",
                "Fix the YAML syntax of the file.",
            ) from error
        items = data.get(self.LIST_KEY) if isinstance(data, dict) else None
        if not isinstance(items, list):
            self.logger.error("The template set %s holds no list under %s.", path, self.LIST_KEY)
            raise SESpecTemplateSetUnreadable(
                f"{path} is not a mapping with a list under {self.LIST_KEY}.",
                f"Write the file as a mapping with the key {self.LIST_KEY} holding a list.",
            )
        return items

    def _entry(self, item: JsonValue) -> SpecTemplate:
        """Validate one raw entry.

        Args:
            item (JsonValue): The raw entry.

        Returns:
            SpecTemplate: The validated entry.

        Raises:
            SESpecTemplateSetUnreadable: If the model refuses the entry.
        """
        try:
            return SpecTemplate.model_validate(item)
        except (SEInvalidSpecTemplateException, ValidationError, ValueError) as error:
            self.logger.error("An entry of the template set is refused: %s", type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{self.folder / self.CATALOG_FILE} holds an entry that is refused: {error}",
                "Fix the entry.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def entries(self) -> List[SpecTemplate]:
        """Read the entries of ``templates.yaml``.

        Returns:
            List[SpecTemplate]: The validated entries, in file order.

        Raises:
            SESpecTemplateSetUnreadable: If the file is unreadable or invalid, two entries share an id or a target,
                or a template file does not exist.
        """
        entries = [self._entry(item) for item in self._items()]
        ids: Set[str] = set()
        targets: Set[str] = set()
        for entry in entries:
            if entry.id in ids:
                self.logger.error("The template set %s holds the id %s twice.", self.folder, entry.id)
                raise SESpecTemplateSetUnreadable(
                    f"{self.folder / self.CATALOG_FILE} holds the id {entry.id} twice.",
                    "Give each entry its own id.",
                )
            if entry.target in targets:
                self.logger.error("The template set %s holds the target %s twice.", self.folder, entry.target)
                raise SESpecTemplateSetUnreadable(
                    f"{self.folder / self.CATALOG_FILE} holds the target {entry.target} twice.",
                    "Give each entry its own target.",
                )
            if not (self.folder / entry.file).is_file():
                self.logger.error("The template set %s names the missing file %s.", self.folder, entry.file)
                raise SESpecTemplateSetUnreadable(
                    f"{self.folder / self.CATALOG_FILE} names the missing file {entry.file}.",
                    "Add the file or remove the entry.",
                )
            ids.add(entry.id)
            targets.add(entry.target)
        self.logger.info("Read %d template entries from %s.", len(entries), self.folder)
        return entries

    def templates(self) -> List[Template]:
        """Give the entries as the templates a renderer renders.

        Returns:
            List[Template]: One template per entry, in file order.

        Raises:
            SESpecTemplateSetUnreadable: If the set is unreadable or invalid.
        """
        templates = [
            Template(id=entry.id, version=entry.version, path=self.folder / entry.file) for entry in self.entries()
        ]
        self.logger.debug("Built %d templates from %s.", len(templates), self.folder)
        return templates
