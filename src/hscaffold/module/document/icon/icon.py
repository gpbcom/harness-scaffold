from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Match, Optional, Pattern

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.icon import DocumentIcon
from hscaffold.module.document.exception import (
    SEDocumentIconListInvalid,
    SEDocumentIconListUnreadable,
    SEDocumentIconUnknown,
    SEDocumentIconWordUnknown,
)
from hscaffold.module.document.legend.legend import DocumentIconLegend


class DocumentIcons:
    """The document icon list, read once, and the icons it gives to every document.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the list.
        LIST_KEY (ClassVar[str]): The key of the list in its section.
        ICON_PATTERN (ClassVar[Pattern[str]]): Matches ``{{icon:<name>}}``.
        BADGE_PATTERN (ClassVar[Pattern[str]]): Matches ``{{badge:<name>}}`` and ``{{badge:<name>:<word>}}``.
        LEGEND_PLACEHOLDER (ClassVar[str]): The placeholder replaced by the legend.
        app_config (AppConfigFile): The file the list is read from.
        logger (Logger): The logger of the class.
        cache (List[DocumentIconCatalog]): The catalogue, once built, or empty.

    Notes:
        - The terminal's personal ``icons`` setting is never read.
    """

    SECTION: ClassVar[str] = "document-icons"
    LIST_KEY: ClassVar[str] = "icons"
    ICON_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\{\{icon:([a-z0-9]+(?:-[a-z0-9]+)*)\}\}")
    BADGE_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\{\{badge:([a-z0-9]+(?:-[a-z0-9]+)*)(?::([^{}]+))?\}\}")
    LEGEND_PLACEHOLDER: ClassVar[str] = "{{legend:icon}}"

    def __init__(
        self,
        catalog: Optional[DocumentIconCatalog] = None,
        app_config: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the list.

        Args:
            catalog(Optional[DocumentIconCatalog]): The list to use, the one of ``app.yaml`` by default.
            app_config (Optional[AppConfigFile]): The file to read the list from, the shipped one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.app_config = app_config if app_config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)
        self.cache: List[DocumentIconCatalog] = [catalog] if catalog else []

    ############################
    # Internal Helpers Methods #
    ############################

    def _name_of(self, raw: JsonValue, position: int) -> str:
        """Name a raw entry for a message.

        Args:
            raw (JsonValue): The raw entry.
            position (int): Its position in the list, from 1.

        Returns:
            str: Its name, or its position when it has none.
        """
        self.logger.debug("Naming the entry at position %d.", position)
        if isinstance(raw, dict):
            name = raw.get("name")
            if isinstance(name, str) and name.strip():
                return repr(name)
        return f"at position {position}"

    def _read(self) -> DocumentIconCatalog:
        """Read the list from the file and validate it.

        Returns:
            DocumentIconCatalog: The catalogue.

        Raises:
            SEDocumentIconListUnreadable: If the section is missing, unreadable or holds no list.
            SEDocumentIconListInvalid: If an entry or the catalogue is refused.
        """
        try:
            section = self.app_config.section(self.SECTION)
        except (SEAppConfigSectionMissing, SEAppConfigUnreadable) as error:
            self.logger.error("Cannot read the document icon list: %s.", type(error).__name__)
            raise SEDocumentIconListUnreadable(
                f"Cannot read the section {self.SECTION!r}.",
                "Add the section to app.yaml, with its list under 'icons'.",
            ) from error
        raw_list = section.get(self.LIST_KEY) if isinstance(section, dict) else None
        if not isinstance(raw_list, list):
            self.logger.error("The section %s holds no list under %s.", self.SECTION, self.LIST_KEY)
            raise SEDocumentIconListUnreadable(
                f"The section {self.SECTION!r} holds no list under {self.LIST_KEY!r}.",
                "Write the entries as a list under 'icons'.",
            )
        entries: List[DocumentIcon] = []
        for position, raw in enumerate(raw_list, start=1):
            try:
                entries.append(DocumentIcon.model_validate(raw))
            except (ValidationError, SEInvalidModelException) as error:
                name = self._name_of(raw, position)
                self.logger.error("Document icon %s refused: %s.", name, type(error).__name__)
                raise SEDocumentIconListInvalid(
                    f"The document icon {name} is refused: {error}",
                    "Give it a kebab-case name, a group, one icon and its words.",
                ) from error
        try:
            return DocumentIconCatalog(icons=entries)
        except (ValidationError, SEInvalidModelException) as error:
            self.logger.error("The document icon list is refused: %s.", type(error).__name__)
            raise SEDocumentIconListInvalid(
                f"The document icon list is refused: {error}",
                "Use each name and each icon once.",
            ) from error

    def _badge_replacement(self, match: Match[str]) -> str:
        """Give the badge of one ``{{badge:...}}`` match.

        Args:
            match (Match[str]): The match of ``BADGE_PATTERN``.

        Returns:
            str: The badge.
        """
        return self.badge(match.group(1), match.group(2))

    def _icon_replacement(self, match: Match[str]) -> str:
        """Give the icon of one ``{{icon:...}}`` match.

        Args:
            match (Match[str]): The match of ``ICON_PATTERN``.

        Returns:
            str: The icon.
        """
        return self.icon(match.group(1))

    ############################
    # Publicly Exposed Methods #
    ############################

    def catalog(self) -> DocumentIconCatalog:
        """Give the list, reading it on the first call.

        Returns:
            DocumentIconCatalog: The catalogue.

        Raises:
            SEDocumentIconListUnreadable: If the section is missing, unreadable or holds no list.
            SEDocumentIconListInvalid: If an entry or the catalogue is refused.
        """
        if not self.cache:
            self.cache.append(self._read())
            self.logger.info("Read %d document icons.", len(self.cache[0].icons))
        return self.cache[0]

    def entry(self, name: str) -> DocumentIcon:
        """Give one entry.

        Args:
            name (str): The name of the entry.

        Returns:
            DocumentIcon: The entry.

        Raises:
            SEDocumentIconUnknown: If no entry has the name.
        """
        for item in self.catalog().icons:
            if item.name == name:
                return item
        self.logger.error("No document icon is named %s.", name)
        raise SEDocumentIconUnknown(
            f"No document icon is named {name!r}.",
            "Use a name of the 'document-icons' list of app.yaml.",
        )

    def icon(self, name: str) -> str:
        """Give the icon of an entry.

        Args:
            name (str): The name of the entry.

        Returns:
            str: The icon.
        """
        return self.entry(name).icon

    def word(self, name: str) -> str:
        """Give the first word of an entry.

        Args:
            name (str): The name of the entry.

        Returns:
            str: The first word.
        """
        return self.entry(name).words[0]

    def badge(self, name: str, word: Optional[str] = None) -> str:
        """Give an icon with one of its words.

        Args:
            name (str): The name of the entry.
            word (Optional[str]): The word, the first one by default.

        Returns:
            str: The icon, a space and the word.

        Raises:
            SEDocumentIconUnknown: If no entry has the name.
            SEDocumentIconWordUnknown: If the word is not one of the words of the entry.
        """
        item = self.entry(name)
        chosen = item.words[0] if word is None else word
        if chosen not in item.words:
            self.logger.error("The word %s is not one of the words of %s.", chosen, name)
            raise SEDocumentIconWordUnknown(
                f"The word {chosen!r} is not one of the words of {name!r}.",
                f"Use one of: {', '.join(item.words)}.",
            )
        return f"{item.icon} {chosen}"

    def heading(self, level: int, name: str, text: str) -> str:
        """Give a Markdown heading with an icon.

        Args:
            level (int): The heading level, the number of ``#``.
            name (str): The name of the entry.
            text (str): The text of the heading.

        Returns:
            str: The heading line.
        """
        return f"{'#' * level} {self.icon(name)} {text}"

    def every_icon(self) -> List[str]:
        """Give every icon.

        Returns:
            List[str]: The icons, in list order.
        """
        return [item.icon for item in self.catalog().icons]

    def fill(self, text: str) -> str:
        """Replace the icon, badge and legend placeholders of a text.

        Args:
            text (str): The text to fill.

        Returns:
            str: The text with the placeholders replaced, everything else unchanged.

        Raises:
            SEDocumentIconUnknown: If a placeholder names an unknown entry.
            SEDocumentIconWordUnknown: If a badge names a word the entry does not have.
        """
        filled = self.ICON_PATTERN.sub(self._icon_replacement, text)
        filled = self.BADGE_PATTERN.sub(self._badge_replacement, filled)
        if self.LEGEND_PLACEHOLDER in filled:
            filled = filled.replace(self.LEGEND_PLACEHOLDER, DocumentIconLegend().render(self.catalog()))
        self.logger.debug("Filled a text of %d characters.", len(filled))
        return filled
