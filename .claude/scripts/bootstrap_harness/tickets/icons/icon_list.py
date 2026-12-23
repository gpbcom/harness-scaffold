from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import yaml

# First-party imports
from bootstrap_harness.tickets.icons.models.exceptions import SEIconListUnknownEntry, SEIconListUnreadable
from bootstrap_harness.tickets.icons.models.icon_entry import IconEntry


class IconList:
    """The one list of icons the documents take theirs from, and the aliases that name its entries.

    Attributes:
        APP_CONFIG (Path): The configuration holding the list, from the root.
        SECTION (str): The section of the configuration that holds the list.
        ALIASES (Path): The file of the heading, state and ID aliases, from the root.
        root (Path): The root of the repository.
        logger (Logger): Logger instance.
        loaded (Optional[List[IconEntry]]): The entries once read, None before.
        aliases (Optional[Dict[str, Dict[str, str]]]): The aliases once read, None before.

    Notes:
        - Nothing is read before it is asked for.
        - The aliases hold names of entries and **never** an icon.
    """

    APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
    SECTION: ClassVar[str] = "document-icons"
    ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the list, reading nothing yet.

        Args:
            root (Path): The root of the repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.loaded: Optional[List[IconEntry]] = None
        self.aliases: Optional[Dict[str, Dict[str, str]]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _words(self, text: str) -> str:
        """Casefold a text and collapse its spaces.

        Args:
            text (str): The text.

        Returns:
            str: The normalised text.
        """
        return " ".join(text.split()).casefold()

    def _fail_unreadable(self, path: Path, why: str) -> SEIconListUnreadable:
        """Log the failure and build the exception for an unreadable file.

        Args:
            path (Path): The file.
            why (str): The reason.

        Returns:
            SEIconListUnreadable: The exception to raise.
        """
        self.logger.error("Cannot read %s: %s.", path, why)
        return SEIconListUnreadable(f"Cannot read {path}: {why}.")

    def _alias_group(self, group: str) -> Dict[str, str]:
        """Return one group of the aliases, reading the file the first time.

        Args:
            group (str): ``headings``, ``states`` or ``kinds``.

        Returns:
            Dict[str, str]: Its words or patterns, with the entry name of each.

        Raises:
            SEIconListUnreadable: When the file is missing or is not a JSON object.
        """
        if self.aliases is None:
            path = self.root / self.ALIASES
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                raise self._fail_unreadable(path, type(error).__name__) from error
            if not isinstance(data, dict):
                raise self._fail_unreadable(path, "not an object")
            self.aliases = {key: value for key, value in data.items() if isinstance(value, dict)}
        found = self.aliases.get(group, {})
        self.logger.debug("Read %d aliases of %s.", len(found), group)
        return found

    def _named(self, name: str) -> IconEntry:
        """Return the entry of a name.

        Args:
            name (str): The entry's name.

        Returns:
            IconEntry: The entry.

        Raises:
            SEIconListUnknownEntry: When no entry has the name.
        """
        for entry in self.entries():
            if entry.name == name:
                return entry
        self.logger.error("No entry %s in the list of icons.", name)
        raise SEIconListUnknownEntry(f"No entry of the list of icons is named {name!r}.")

    def _by_words(self, words: str, group: Optional[str], aliases: str) -> Optional[IconEntry]:
        """Find the entry one of whose words is the given words, else through an alias.

        Args:
            words (str): The words to look for.
            group (Optional[str]): The group the entry must be in, None for any.
            aliases (str): The group of aliases to fall back on.

        Returns:
            Optional[IconEntry]: The entry, or None.
        """
        wanted = self._words(words)
        known = self._alias_group(aliases)
        for entry in self.entries():
            if group is not None and entry.group != group:
                continue
            if wanted in [self._words(word) for word in entry.words]:
                return entry
        for alias, name in known.items():
            if self._words(alias) == wanted:
                return self._named(name)
        self.logger.debug("No entry for the words %s.", wanted)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def entries(self) -> List[IconEntry]:
        """Return the entries of the list, in order.

        Returns:
            List[IconEntry]: The entries.

        Raises:
            SEIconListUnreadable: When the configuration or its section is missing or unreadable.
        """
        if self.loaded is not None:
            return self.loaded
        path = self.root / self.APP_CONFIG
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            raise self._fail_unreadable(path, type(error).__name__) from error
        section = data.get(self.SECTION) if isinstance(data, dict) else None
        rows = section.get("icons") if isinstance(section, dict) else None
        if not isinstance(rows, list):
            raise self._fail_unreadable(path, f"no {self.SECTION} section with icons")
        try:
            loaded = [
                IconEntry(str(row["name"]), str(row["group"]), str(row["icon"]), tuple(str(w) for w in row["words"]))
                for row in rows
            ]
        except (KeyError, TypeError) as error:
            raise self._fail_unreadable(path, f"malformed icon entry ({type(error).__name__})") from error
        self.loaded = loaded
        self.logger.debug("Read %d icon entries.", len(loaded))
        return loaded

    def icon_of(self, name: str) -> str:
        """Return the icon of an entry.

        Args:
            name (str): The entry's name.

        Returns:
            str: The icon.
        """
        return self._named(name).icon

    def every_icon(self) -> List[str]:
        """Return the icon of every entry, in order.

        Returns:
            List[str]: The icons.
        """
        return [entry.icon for entry in self.entries()]

    def for_heading(self, words: str) -> Optional[IconEntry]:
        """Return the entry of a heading's words.

        Args:
            words (str): The heading's words.

        Returns:
            Optional[IconEntry]: The entry, or None.
        """
        return self._by_words(words, None, "headings")

    def for_state(self, words: str) -> Optional[IconEntry]:
        """Return the state entry of a state's words.

        Args:
            words (str): The state's words.

        Returns:
            Optional[IconEntry]: The entry, or None.
        """
        return self._by_words(words, "state", "states")

    def for_kind(self, spec_id: str) -> Optional[IconEntry]:
        """Return the entry of the first pattern that matches an ID entirely.

        Args:
            spec_id (str): The ID.

        Returns:
            Optional[IconEntry]: The entry, or None.
        """
        for pattern, name in self._alias_group("kinds").items():
            if re.fullmatch(pattern, spec_id):
                return self._named(name)
        self.logger.debug("No kind for the ID %s.", spec_id)
        return None
