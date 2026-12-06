from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue


class SettingsMerge:
    """Merge the harness's part of a settings document with the team's own keys, without touching the disk.

    Attributes:
        logger (Logger): The logger of the merge.

    Notes:
        - **The content of a settings value is never logged**, only key counts and names.
        - No method mutates its arguments: each returns new objects.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the merge.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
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
