from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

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
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey
from hscaffold.model.engine.managed.settings.part.part import SettingsPart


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

    def _item_name(self, path: str, item: JsonValue) -> str:
        """Name one item of a list.

        Args:
            path (str): The dotted path of the list.
            item (JsonValue): The item.

        Returns:
            str: The path followed by the item's JSON, its keys sorted, between square brackets.
        """
        return f"{path}[{json.dumps(item, sort_keys=True, ensure_ascii=False, default=str)}]"

    def _hash(self, value: JsonValue) -> str:
        """Hash a value in its canonical JSON.

        Args:
            value (JsonValue): The value.

        Returns:
            str: The ``sha256:`` digest, a TOML date or time read as its text.
        """
        return self.text_file.digest(
            json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode("utf-8")
        )

    def _leaves(self, data: Dict[str, JsonValue], prefix: str) -> List[Tuple[str, str]]:
        """List the name and the hash of every leaf of a mapping, each item of a list being a leaf.

        Args:
            data (Dict[str, JsonValue]): The mapping.
            prefix (str): The dotted path of the mapping, empty at the top.

        Returns:
            List[Tuple[str, str]]: The names, stripped as ``ManagedKey`` holds them, and hashes, unsorted.
        """
        self.logger.debug("Listing the leaves of %d keys.", len(data))
        leaves: List[Tuple[str, str]] = []
        for key, value in data.items():
            path = f"{prefix}{key}"
            if isinstance(value, dict):
                leaves.extend(self._leaves(value, f"{path}."))
            elif isinstance(value, list):
                leaves.extend((self._item_name(path, item).strip(), self._hash(item)) for item in value)
            else:
                leaves.append((path.strip(), self._hash(value)))
        return leaves

    def _select(self, current: Dict[str, JsonValue], wanted: Set[Tuple[str, str]], prefix: str) -> Dict[str, JsonValue]:
        """Pick the part of a mapping whose leaves have a wanted name and hash.

        Args:
            current (Dict[str, JsonValue]): The mapping already in the file.
            wanted (Set[Tuple[str, str]]): The names and hashes to pick.
            prefix (str): The dotted path of the mapping, empty at the top.

        Returns:
            Dict[str, JsonValue]: A new mapping, without the mappings and lists that hold nothing wanted.
        """
        self.logger.debug("Selecting from %d keys.", len(current))
        selected: Dict[str, JsonValue] = {}
        for key, value in current.items():
            path = f"{prefix}{key}"
            if isinstance(value, dict):
                nested = self._select(value, wanted, f"{path}.")
                if nested:
                    selected[key] = nested
            elif isinstance(value, list):
                items: List[JsonValue] = [
                    item for item in value if (self._item_name(path, item).strip(), self._hash(item)) in wanted
                ]
                if items:
                    selected[key] = items
            elif (path.strip(), self._hash(value)) in wanted:
                selected[key] = value
        return selected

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
                        names.append(self._item_name(path, item))
            elif held != value:
                names.append(path)
        return names

    def _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue]:
        """Parse the text of a settings file.

        Args:
            path (Path): The file the text is for, named in a refusal.
            text (str): The text, without a byte order mark.

        Returns:
            Dict[str, JsonValue]: The JSON object.

        Raises:
            SESettingsFileUnparsable: If the text is not JSON, or not a JSON object.
        """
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
        self.logger.debug("Parsed %d keys for %s.", len(data), path)
        return data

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
        data = self._parse_text(path, text)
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

    def _merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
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

    def _remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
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

    def _write_rest(self, path: Path, text: str, rest: Dict[str, JsonValue]) -> bool:
        """Write what is left of a settings file after a removal, deleting the file when nothing is left.

        Args:
            path (Path): The file cleaned.
            text (str): The text the file holds.
            rest (Dict[str, JsonValue]): The settings left.

        Returns:
            bool: ``True`` when the disk changed.

        Raises:
            SESettingsFileUnwritable: If the file cannot be written or removed.
        """
        if not rest:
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
        new_text = self.to_text(rest)
        if new_text == text:
            self.logger.info("%s holds no harness key.", path)
            return False
        self._store(path, new_text)
        self.logger.info("Removed the harness keys from %s.", path)
        return True

    def _inspect(self, root: Path, path: str) -> Tuple[Dict[str, JsonValue], List[DriftFinding]]:
        """Read a settings file to check it.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root, with ``/``.

        Returns:
            Tuple[Dict[str, JsonValue], List[DriftFinding]]: The settings and no finding, or an empty mapping and the
                one finding that says why the file cannot be checked.
        """
        file = root / path
        if not file.exists():
            self.logger.debug("%s is missing.", file)
            return {}, [DriftFinding(path=path, state=DriftState.MISSING)]
        try:
            return self._load(file)[1], []
        except SESettingsFileError as error:
            self.logger.warning("%s cannot be checked: %s.", file, type(error).__name__)
            return {}, [DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.cause)]

    def _drifted(self, path: str, names: List[str]) -> DriftReport:
        """Report the drifted keys of a file.

        Args:
            path (str): The file's path relative to the root.
            names (List[str]): The names of the drifted keys.

        Returns:
            DriftReport: One drifted finding per name.
        """
        self.logger.info("%s differs in %d keys.", path, len(names))
        return DriftReport(
            findings=[DriftFinding(path=path, state=DriftState.DRIFTED, detail=name) for name in names],
        )

    ############################
    # Publicly Exposed Methods #
    ############################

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
        self.logger.debug("Digesting %d harness keys.", len(harness))
        return self._hash(harness)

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
        new_text = self.to_text(self._merge(current, harness))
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
        return self._write_rest(path, text, self._remove(current, harness))

    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport:
        """Check a settings file key by key, without writing.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root, with ``/``.
            harness (Dict[str, JsonValue]): The harness's part of the settings.

        Returns:
            DriftReport: One missing finding, one unreadable finding, or one drifted finding per key.
        """
        current, findings = self._inspect(root, path)
        if findings:
            self.logger.debug("%s cannot be compared.", path)
            return DriftReport(findings=findings)
        return self._drifted(path, self.differences(current, harness))

    def parse(self, path: str, text: str) -> SettingsPart:
        """Read the harness's part of a rendered file.

        Args:
            path (str): The file's path relative to the root, with ``/``.
            text (str): The rendered text, with or without a byte order mark.

        Returns:
            SettingsPart: The part of the path.

        Raises:
            SESettingsFileUnparsable: If the text is not JSON, or not a JSON object.
        """
        data = self._parse_text(Path(path), text.removeprefix("\ufeff"))
        self.logger.debug("Parsed the part of %s.", path)
        return SettingsPart.model_validate({"path": path, "data": data})

    def managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]:
        """List the keys the harness writes, each with the hash of its value.

        Args:
            harness (Dict[str, JsonValue]): The harness's part of the settings.

        Returns:
            List[ManagedKey]: One key per leaf and per item of a list, sorted by key.
        """
        keys = [ManagedKey(key=name, hash=digest) for name, digest in sorted(set(self._leaves(harness, "")))]
        self.logger.debug("Found %d managed keys.", len(keys))
        return keys

    def changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]:
        """Name the managed keys that the current settings lack or hold with another value.

        Args:
            current (Dict[str, JsonValue]): The settings in the file.
            keys (Sequence[ManagedKey]): The keys the harness wrote.

        Returns:
            List[str]: The sorted names.
        """
        held = set(self._leaves(current, ""))
        names = sorted(entry.key for entry in keys if (entry.key, entry.hash) not in held)
        self.logger.debug("Found %d changed keys out of %d.", len(names), len(keys))
        return names

    def key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport:
        """Check the managed keys of a settings file, without writing.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root, with ``/``.
            keys (Sequence[ManagedKey]): The keys the harness wrote.

        Returns:
            DriftReport: One missing finding, one unreadable finding, or one drifted finding per changed key.
        """
        current, findings = self._inspect(root, path)
        if findings:
            self.logger.debug("%s cannot be compared.", path)
            return DriftReport(findings=findings)
        return self._drifted(path, self.changed_keys(current, keys))

    def remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool:
        """Remove the managed keys that still hold the value written, keeping every other key.

        Args:
            path (Path): The file to clean, which may be absent.
            keys (Sequence[ManagedKey]): The keys the harness wrote.

        Returns:
            bool: ``True`` when the disk changed.

        Raises:
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file cannot be parsed.
            SESettingsFileUnwritable: If the file cannot be written or removed.
        """
        if not path.exists():
            self.logger.debug("%s is absent, no key to remove.", path)
            return False
        text, current = self._load(path)
        selected = self._select(current, {(entry.key, entry.hash) for entry in keys}, "")
        if not selected:
            self.logger.info("%s holds no unchanged harness key.", path)
            return False
        return self._write_rest(path, text, self._remove(current, selected))
