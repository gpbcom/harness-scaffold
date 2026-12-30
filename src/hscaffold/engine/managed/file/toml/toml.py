from __future__ import annotations

# Standard library imports
import copy
import tomllib
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import tomlkit
from pydantic import JsonValue
from tomlkit.exceptions import TOMLKitError

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import SESettingsFileUnparsable, SESettingsFileUnwritable
from hscaffold.engine.managed.file.settings.settings import SettingsFile


class TomlSettingsFile(SettingsFile):
    """A TOML settings file managed key by key, the team's order, comments and formatting kept.

    Attributes:
        INDENT (ClassVar[int]): The indentation of the JSON written, inherited and unused by TOML.
        text_file (TextFile): The reader, writer and hasher of the file's text.
        logger (Logger): The logger of the file.

    Notes:
        - **The content of a settings value is never logged**, only paths, key names and counts.
        - A file is read as a ``tomlkit`` document, which is edited in a copy, while ``parse`` gives plain data.
        - A text that does not read back with ``tomllib`` to the data it renders is refused and never written.
    """

    def __init__(
        self,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the TOML settings file handler.

        Args:
            text_file (Optional[TextFile]): The text reader and writer to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(text_file)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _plain(self, value: JsonValue) -> JsonValue:
        """Turn a value of a ``tomlkit`` document into plain data.

        Args:
            value (JsonValue): A value of a document, or plain data.

        Returns:
            JsonValue: The plain data, a boolean of an array included.

        Notes:
            - Runs for every event: the callers that hash or name the values log the outcome.
        """
        unwrap = getattr(value, "unwrap", None)
        return unwrap() if unwrap else value

    def _item_name(self, path: str, item: JsonValue) -> str:
        """Name one item of a list, as the same item of a JSON file is named.

        Args:
            path (str): The dotted path of the list.
            item (JsonValue): The item.

        Returns:
            str: The path followed by the item's JSON between square brackets.
        """
        return super()._item_name(path, self._plain(item))

    def _hash(self, value: JsonValue) -> str:
        """Hash a value in its canonical JSON, as the same value of a JSON file is hashed.

        Args:
            value (JsonValue): The value.

        Returns:
            str: The ``sha256:`` digest.
        """
        return super()._hash(self._plain(value))

    def _reads_back(self, data: Dict[str, JsonValue]) -> bool:
        """Tell whether the TOML text of some data reads back to that data.

        Args:
            data (Dict[str, JsonValue]): A document, or plain data.

        Returns:
            bool: ``True`` when ``tomllib`` reads the rendered text as the same data.
        """
        try:
            read = tomllib.loads(tomlkit.dumps(data))
        except (TOMLKitError, tomllib.TOMLDecodeError) as error:
            self.logger.debug("The rendered text cannot be read back: %s.", type(error).__name__)
            return False
        return self._hash(read) == self._hash(data)

    def _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue]:
        """Parse the text of a settings file into plain data.

        Args:
            path (Path): The file the text is for, named in a refusal.
            text (str): The text, without a byte order mark.

        Returns:
            Dict[str, JsonValue]: The TOML document as plain data.

        Raises:
            SESettingsFileUnparsable: If the text is not TOML.
        """
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SESettingsFileUnparsable(
                f"{path} is not valid TOML.",
                "Fix the file by hand, then run the command again.",
            ) from error
        self.logger.debug("Parsed %d keys for %s.", len(data), path)
        return data

    def _load(self, path: Path) -> Tuple[str, Dict[str, JsonValue]]:
        """Read a settings file as a document that keeps its formatting.

        Args:
            path (Path): The file to read, which may be absent.

        Returns:
            Tuple[str, Dict[str, JsonValue]]: The normalised text, empty when absent, and the document.

        Raises:
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file is not TOML.
        """
        text = super()._load(path)[0]
        try:
            document = tomlkit.parse(text)
        except TOMLKitError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SESettingsFileUnparsable(
                f"{path} is not valid TOML.",
                "Fix the file by hand, then run the command again.",
            ) from error
        self.logger.debug("Loaded the document of %s.", path)
        return text, document

    def _merge_into(self, table: Dict[str, JsonValue], harness: Dict[str, JsonValue], inline: bool) -> None:
        """Merge the harness's part into a table of a document, in place.

        Args:
            table (Dict[str, JsonValue]): The table to change, a copy of the file's.
            harness (Dict[str, JsonValue]): The harness's part of the table.
            inline (bool): Whether a new table is written inline, and a replaced key added anew.
        """
        self.logger.debug("Merging %d harness keys into a table.", len(harness))
        for key, value in harness.items():
            held = table.get(key)
            if isinstance(held, dict) and isinstance(value, dict):
                self._merge_into(held, value, inline)
            elif isinstance(held, list) and isinstance(value, list):
                present: List[JsonValue] = [self._plain(item) for item in held]
                for item in [item for item in value if item not in present]:
                    held.append(copy.deepcopy(item))
            elif key not in table or self._hash(held) != self._hash(value):
                new = copy.deepcopy(value)
                if inline and key in table:
                    del table[key]
                if inline and isinstance(new, dict):
                    inline_table = tomlkit.inline_table()
                    inline_table.update(new)
                    table[key] = inline_table
                else:
                    table[key] = new

    def _merge_dicts(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Merge the harness's part into a copy of a document.

        Args:
            current (Dict[str, JsonValue]): The document of the file.
            harness (Dict[str, JsonValue]): The harness's mapping.

        Returns:
            Dict[str, JsonValue]: A new document.

        Notes:
            - A table added inside dotted keys as a header would take the keys after it, so it is then written inline.
        """
        self.logger.debug("Merging %d harness keys into a document.", len(harness))
        merged = copy.deepcopy(current)
        self._merge_into(merged, harness, False)
        if not self._reads_back(merged):
            self.logger.debug("Writing the new tables inline.")
            merged = copy.deepcopy(current)
            self._merge_into(merged, harness, True)
        return merged

    def _remove_from(self, table: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> None:
        """Remove the harness's part from a table of a document, in place.

        Args:
            table (Dict[str, JsonValue]): The table to change, a copy of the file's.
            harness (Dict[str, JsonValue]): The harness's part of the table.
        """
        self.logger.debug("Removing %d harness keys from a table.", len(harness))
        for key in [key for key in table if key in harness]:
            held = table[key]
            value = harness[key]
            if isinstance(held, dict) and isinstance(value, dict):
                self._remove_from(held, value)
                if held:
                    continue
            elif isinstance(held, list) and isinstance(value, list):
                for index in reversed(range(len(held))):
                    if held[index] in list(value):
                        del held[index]
                if held:
                    continue
            del table[key]

    def _remove_dicts(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Remove the harness's part from a copy of a document.

        Args:
            current (Dict[str, JsonValue]): The document of the file.
            harness (Dict[str, JsonValue]): The harness's mapping.

        Returns:
            Dict[str, JsonValue]: A new document.
        """
        self.logger.debug("Removing %d harness keys from a document.", len(harness))
        kept = copy.deepcopy(current)
        self._remove_from(kept, harness)
        return kept

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_text(self, data: Dict[str, JsonValue]) -> str:
        """Render a document or plain data as the text of the file.

        Args:
            data (Dict[str, JsonValue]): The document, or plain data.

        Returns:
            str: The TOML ending with one line feed.

        Raises:
            SESettingsFileUnwritable: If the data cannot be written as TOML that reads back the same.
        """
        if not self._reads_back(data):
            self.logger.error("The settings cannot be rendered as TOML.")
            raise SESettingsFileUnwritable(
                "The settings cannot be written as TOML that reads back the same.",
                "Simplify the dotted or split tables of the file, then run the command again.",
            )
        text = tomlkit.dumps(data).rstrip("\n") + "\n"
        self.logger.debug("Rendered %d top-level keys as TOML.", len(data))
        return text
