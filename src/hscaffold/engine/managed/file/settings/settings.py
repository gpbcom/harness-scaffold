from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import (
    SESettingsFileError,
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnwritable,
)
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.report import DriftReport


class SettingsFile:
    """A JSON settings file managed key by key: read, merged, uninstalled and checked without touching the team's keys.

    Attributes:
        INDENT (ClassVar[int]): The indentation of the JSON written.
        text_file (TextFile): The reader, writer and hasher of the file's text.
        logger (Logger): The logger of the file.

    Notes:
        - **The content of a settings value is never logged**, only paths, key names and counts.
        - No method mutates its arguments: each returns new objects.
        - A refusal writes nothing.
    """

    INDENT: ClassVar[int] = 2

    def __init__(
        self,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the settings file handler.

        Args:
            text_file (Optional[TextFile]): The text reader and writer to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _merge_dicts(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Merge two mappings key by key, appending the missing list items.

        Args:
            current (Dict[str, JsonValue]): The mapping already in the file.
            harness (Dict[str, JsonValue]): The harness's mapping.

        Returns:
            Dict[str, JsonValue]: A new mapping.
        """
        self.logger.debug("Merging %d harness keys into %d current keys.", len(harness), len(current))
        merged: Dict[str, JsonValue] = dict(current)
        for key, value in harness.items():
            held = merged.get(key)
            if isinstance(held, dict) and isinstance(value, dict):
                merged[key] = self._merge_dicts(held, value)
            elif isinstance(held, list) and isinstance(value, list):
                items: List[JsonValue] = list(held)
                items.extend(item for item in value if item not in held)
                merged[key] = items
            else:
                merged[key] = value
        return merged

    def _remove_dicts(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Remove the harness's part from a mapping.

        Args:
            current (Dict[str, JsonValue]): The mapping already in the file.
            harness (Dict[str, JsonValue]): The harness's mapping.

        Returns:
            Dict[str, JsonValue]: A new mapping.
        """
        self.logger.debug("Removing %d harness keys from %d current keys.", len(harness), len(current))
        kept: Dict[str, JsonValue] = {}
        for key, held in current.items():
            if key not in harness:
                kept[key] = held
                continue
            value = harness[key]
            if isinstance(held, dict) and isinstance(value, dict):
                rest_dict = self._remove_dicts(held, value)
                if rest_dict:
                    kept[key] = rest_dict
            elif isinstance(held, list) and isinstance(value, list):
                rest_list: List[JsonValue] = [item for item in held if item not in value]
                if rest_list:
                    kept[key] = rest_list
        return kept

    def _compare(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue], prefix: str) -> List[str]:
        """Name the parts of a mapping that the current one lacks or holds differently.

        Args:
            current (Dict[str, JsonValue]): The mapping already in the file.
            harness (Dict[str, JsonValue]): The harness's mapping.
            prefix (str): The dotted path of the mapping, empty at the top.

        Returns:
            List[str]: The names found, unsorted.
        """
        self.logger.debug("Comparing %d harness keys under %r.", len(harness), prefix)
        names: List[str] = []
        for key, value in harness.items():
            path = f"{prefix}{key}"
            if key not in current:
                names.append(path)
                continue
            held = current[key]
            if isinstance(value, dict) and isinstance(held, dict):
                names.extend(self._compare(held, value, f"{path}."))
            elif isinstance(value, list) and isinstance(held, list):
                for item in value:
                    if item not in held:
                        names.append(f"{path}[{json.dumps(item, sort_keys=True, ensure_ascii=False)}]")
            elif held != value:
                names.append(path)
        return names

    def _load(self, path: Path) -> Tuple[str, Dict[str, JsonValue]]:
        """Read a settings file and parse it.

        Args:
            path (Path): The file to read, which may be absent.

        Returns:
            Tuple[str, Dict[str, JsonValue]]: The normalised text, empty when absent, and the JSON object.

        Raises:
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file is not JSON, or not a JSON object.
        """
        if not path.exists():
            self.logger.debug("%s is absent.", path)
            return "", {}
        try:
            text = self.text_file.read(path)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read %s.", path)
            raise SESettingsFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        try:
            data = json.loads(text)
        except ValueError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SESettingsFileUnparsable(
                f"{path} is not valid JSON.",
                "Fix the file by hand, then run the command again.",
            ) from error
        if not isinstance(data, dict):
            self.logger.error("%s is not a JSON object.", path)
            raise SESettingsFileUnparsable(
                f"{path} is not a JSON object.",
                "Make its top level a JSON object, then run the command again.",
            )
        self.logger.debug("Read %d keys from %s.", len(data), path)
        return text, data

    def _store(self, path: Path, text: str) -> None:
        """Write a settings file.

        Args:
            path (Path): The file to write.
            text (str): The text to write.

        Raises:
            SESettingsFileUnwritable: If the file cannot be written.
        """
        try:
            self.text_file.write(path, text)
        except SETextFileUnwritable as error:
            self.logger.error("Cannot write %s.", path)
            raise SESettingsFileUnwritable(
                f"Cannot write {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Merge the harness's part into the team's settings.

        Args:
            current (Dict[str, JsonValue]): The settings already in the file.
            harness (Dict[str, JsonValue]): The harness's part.

        Returns:
            Dict[str, JsonValue]: A new document, the team's keys first.
        """
        merged = self._merge_dicts(current, harness)
        self.logger.info("Merged the settings into %d top-level keys.", len(merged))
        return merged

    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Remove the harness's part from the settings, keeping the team's keys.

        Args:
            current (Dict[str, JsonValue]): The settings in the file.
            harness (Dict[str, JsonValue]): The harness's part.

        Returns:
            Dict[str, JsonValue]: A new document without the harness's part.
        """
        kept = self._remove_dicts(current, harness)
        self.logger.info("Removed the harness's part, %d top-level keys kept.", len(kept))
        return kept

    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]:
        """Name each part of the harness's settings that the current ones lack or hold differently.

        Args:
            current (Dict[str, JsonValue]): The settings in the file.
            harness (Dict[str, JsonValue]): The harness's part.

        Returns:
            List[str]: The sorted names, empty when the current settings hold the whole harness part.
        """
        names = sorted(self._compare(current, harness, ""))
        self.logger.debug("Found %d differences from the harness's part.", len(names))
        return names

    def read(self, path: Path) -> Dict[str, JsonValue]:
        """Read a settings file as a JSON object.

        Args:
            path (Path): The file to read.

        Returns:
            Dict[str, JsonValue]: The object, empty when the file is absent.

        Raises:
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file is not JSON, or not a JSON object.
        """
        return self._load(path)[1]

    def to_text(self, data: Dict[str, JsonValue]) -> str:
        """Render a settings object as the text of the file.

        Args:
            data (Dict[str, JsonValue]): The object, its keys in their order.

        Returns:
            str: The indented JSON followed by a line feed.
        """
        return json.dumps(data, indent=self.INDENT, ensure_ascii=False) + "\n"

    def digest(self, harness: Dict[str, JsonValue]) -> str:
        """Compute the digest a manifest entry of a key-managed file holds.

        Args:
            harness (Dict[str, JsonValue]): The harness's part of the settings.

        Returns:
            str: The digest of the harness's part in canonical JSON.
        """
        canonical = json.dumps(harness, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        self.logger.debug("Digesting %d harness keys.", len(harness))
        return self.text_file.digest(canonical.encode("utf-8"))

    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool:
        """Merge the harness's part into a settings file.

        Args:
            path (Path): The file to upgrade, which may be absent.
            harness (Dict[str, JsonValue]): The harness's part of the settings.

        Returns:
            bool: ``True`` when the file was written.

        Raises:
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file is not a JSON object.
            SESettingsFileUnwritable: If the file cannot be written.
        """
        text, current = self._load(path)
        new_text = self.to_text(self.merge(current, harness))
        if new_text == text:
            self.logger.info("%s is already up to date.", path)
            return False
        self._store(path, new_text)
        self.logger.info("Upgraded %s.", path)
        return True

    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool:
        """Remove the harness's part from a settings file, deleting the file when nothing is left.

        Args:
            path (Path): The file to clean.
            harness (Dict[str, JsonValue]): The harness's part of the settings.

        Returns:
            bool: ``True`` when the disk changed.

        Raises:
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file is not a JSON object.
            SESettingsFileUnwritable: If the file cannot be written or removed.
        """
        if not path.exists():
            self.logger.debug("%s is absent, nothing to uninstall.", path)
            return False
        text, current = self._load(path)
        result = self.remove(current, harness)
        if not result:
            try:
                path.unlink()
            except OSError as error:
                self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
                raise SESettingsFileUnwritable(
                    f"Cannot remove {path}.",
                    "Check that you may write to its folder.",
                ) from error
            self.logger.info("Removed %s.", path)
            return True
        new_text = self.to_text(result)
        if new_text == text:
            self.logger.info("%s holds no harness key.", path)
            return False
        self._store(path, new_text)
        self.logger.info("Removed the harness keys from %s.", path)
        return True

    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport:
        """Check a settings file key by key, without writing.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root, with ``/``.
            harness (Dict[str, JsonValue]): The harness's part of the settings.

        Returns:
            DriftReport: One missing finding, one unreadable finding, or one drifted finding per key.
        """
        file = root / path
        if not file.exists():
            self.logger.debug("%s is missing.", file)
            return DriftReport(findings=[DriftFinding(path=path, state=DriftState.MISSING)])
        try:
            current = self.read(file)
        except SESettingsFileError as error:
            self.logger.warning("%s cannot be checked: %s.", file, type(error).__name__)
            return DriftReport(
                findings=[DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.cause)],
            )
        names: List[str] = self.differences(current, harness)
        self.logger.info("%s differs in %d keys.", file, len(names))
        return DriftReport(
            findings=[DriftFinding(path=path, state=DriftState.DRIFTED, detail=name) for name in names],
        )
