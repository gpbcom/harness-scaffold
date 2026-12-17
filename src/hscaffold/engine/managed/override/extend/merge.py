from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, Dict, FrozenSet, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.model.engine.managed.override.enums import OverrideFormat, OverrideMode
from hscaffold.model.engine.managed.override.exception import SEInvalidOverrideException
from hscaffold.model.engine.managed.override.override import Override


class OverrideMerge:
    """Merge an override into the generated text of its target, without touching the disk.

    Attributes:
        HEADER_TEXT (ClassVar[str]): The text of the header that makes an override extend its target.
        THREE_WAY_TEXT (ClassVar[str]): The text of the header that makes an override merge three ways.
        JSON_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes of the JSON targets.
        YAML_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes of the YAML targets.
        MARKUP_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes whose comments are written ``<!-- -->``.
        SLASH_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes whose comments start with ``//``.
        logger (Logger): The logger of the merge.

    Notes:
        - **The content of an override is never logged**, only paths and type names.
        - The same inputs give the same bytes.
    """

    HEADER_TEXT: ClassVar[str] = "hscaffold-override: extend"
    THREE_WAY_TEXT: ClassVar[str] = "hscaffold-override: three-way"
    JSON_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".json"})
    YAML_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".yaml", ".yml"})
    MARKUP_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".md", ".markdown", ".html", ".xml"})
    SLASH_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".json", ".jsonc", ".js", ".ts"})

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the merge.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _invalid(self, path: str, problem: str, action: str) -> SEOverrideInvalid:
        """Build the error of an override that cannot be used.

        Args:
            path (str): The target path of the override.
            problem (str): The end of the cause, such as ``is not valid JSON``.
            action (str): What to do about it.

        Returns:
            SEOverrideInvalid: The error to raise.
        """
        return SEOverrideInvalid(f"The override of {path} {problem}.", action)

    def _suffix(self, path: str) -> str:
        """Return the lower-cased suffix of a path.

        Args:
            path (str): The target path.

        Returns:
            str: The suffix, with its dot, or an empty string.
        """
        return PurePosixPath(path).suffix.lower()

    def _load_json(self, path: str, text: str) -> JsonValue:
        """Parse a JSON text.

        Args:
            path (str): The target path, for the error.
            text (str): The text to parse.

        Returns:
            JsonValue: The parsed value.

        Raises:
            SEOverrideInvalid: If the text is not valid JSON.
        """
        try:
            value: JsonValue = json.loads(text)
        except ValueError as error:
            self.logger.error("The override of %s %s.", path, "is not valid JSON")
            raise self._invalid(path, "is not valid JSON", "Fix the JSON of the override or of its target.") from error
        return value

    def _load_yaml(self, path: str, text: str) -> JsonValue:
        """Parse a YAML text.

        Args:
            path (str): The target path, for the error.
            text (str): The text to parse.

        Returns:
            JsonValue: The parsed value, ``None`` for an empty document.

        Raises:
            SEOverrideInvalid: If the text is not valid YAML.
        """
        try:
            value: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("The override of %s %s.", path, "is not valid YAML")
            raise self._invalid(path, "is not valid YAML", "Fix the YAML of the override or of its target.") from error
        return value

    def _mapping(self, path: str, value: JsonValue) -> Dict[str, JsonValue]:
        """Require a mapping, an empty document counting as an empty one.

        Args:
            path (str): The target path, for the error.
            value (JsonValue): The parsed value.

        Returns:
            Dict[str, JsonValue]: The mapping.

        Raises:
            SEOverrideInvalid: If the value is not a mapping.
        """
        self.logger.debug("Checking that the override of %s holds a mapping.", path)
        if value is None:
            return {}
        if isinstance(value, dict):
            return value
        self.logger.error("The override of %s %s.", path, "must be a mapping to extend")
        raise self._invalid(path, "must be a mapping to extend", "Make the override and its target mappings.")

    def _deep_merge(self, generated: Dict[str, JsonValue], override: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Merge two mappings key by key, appending lists, without mutating them.

        Args:
            generated (Dict[str, JsonValue]): The generated mapping.
            override (Dict[str, JsonValue]): The override's mapping.

        Returns:
            Dict[str, JsonValue]: A new mapping.
        """
        self.logger.debug("Merging %d override keys into %d generated keys.", len(override), len(generated))
        merged: Dict[str, JsonValue] = dict(generated)
        for key, value in override.items():
            current = merged.get(key)
            if isinstance(current, dict) and isinstance(value, dict):
                merged[key] = self._deep_merge(current, value)
            elif isinstance(current, list) and isinstance(value, list):
                appended: List[JsonValue] = [*current, *value]
                merged[key] = appended
            else:
                merged[key] = value
        return merged

    def _merge_json(self, generated: str, override: Override) -> str:
        """Extend a JSON target.

        Args:
            generated (str): The generated text.
            override (Override): The override.

        Returns:
            str: The merged JSON.
        """
        self.logger.debug("Extending the JSON target %s.", override.path)
        left = self._load_json(override.path, generated)
        right = self._load_json(override.path, override.content)
        merged = self._deep_merge(self._mapping(override.path, left), self._mapping(override.path, right))
        return json.dumps(merged, indent=2, ensure_ascii=False) + "\n"

    def _merge_yaml(self, generated: str, override: Override) -> str:
        """Extend a YAML target.

        Args:
            generated (str): The generated text.
            override (Override): The override.

        Returns:
            str: The merged YAML.
        """
        self.logger.debug("Extending the YAML target %s.", override.path)
        left = self._load_yaml(override.path, generated)
        right = self._load_yaml(override.path, override.content)
        merged = self._deep_merge(self._mapping(override.path, left), self._mapping(override.path, right))
        return yaml.safe_dump(merged, allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096)

    def _merge_text(self, generated: str, override: Override) -> str:
        """Extend a text target by appending the override.

        Args:
            generated (str): The generated text.
            override (Override): The override.

        Returns:
            str: The generated text, then the override.
        """
        self.logger.debug("Extending the text target %s.", override.path)
        separator = "\n" if generated and not generated.endswith("\n") else ""
        return generated + separator + override.content

    def _comment(self, path: str, text: str) -> str:
        """Wrap a header text in the comment of a target's type.

        Args:
            path (str): The target path.
            text (str): The header text.

        Returns:
            str: The header, with no line end.
        """
        suffix = self._suffix(path)
        self.logger.debug("Choosing the header of a target with the suffix %r.", suffix)
        if suffix in self.MARKUP_SUFFIXES:
            return f"<!-- {text} -->"
        if suffix in self.SLASH_SUFFIXES:
            return f"// {text}"
        return f"# {text}"

    def _replace(self, override: Override, target: OverrideFormat) -> str:
        """Replace a target, checking structured content first.

        Args:
            override (Override): The override.
            target (OverrideFormat): The format of the target.

        Returns:
            str: The content of the override, unchanged.
        """
        match target:
            case OverrideFormat.JSON:
                self._load_json(override.path, override.content)
            case OverrideFormat.YAML:
                self._load_yaml(override.path, override.content)
            case OverrideFormat.TEXT:
                self.logger.debug("Replacing a text target %s.", override.path)
        return override.content

    ############################
    # Publicly Exposed Methods #
    ############################

    def target_format(self, path: str) -> OverrideFormat:
        """Choose the format of a target from its suffix.

        Args:
            path (str): The target path.

        Returns:
            OverrideFormat: JSON, YAML or TEXT.
        """
        suffix = self._suffix(path)
        self.logger.debug("Choosing the format of a target with the suffix %r.", suffix)
        if suffix in self.JSON_SUFFIXES:
            return OverrideFormat.JSON
        if suffix in self.YAML_SUFFIXES:
            return OverrideFormat.YAML
        return OverrideFormat.TEXT

    def header(self, path: str) -> str:
        """Return the extend header line of a target's type.

        Args:
            path (str): The target path.

        Returns:
            str: The header, with no line end.
        """
        return self._comment(path, self.HEADER_TEXT)

    def three_way_header(self, path: str) -> str:
        """Return the three-way header line of a target's type.

        Args:
            path (str): The target path.

        Returns:
            str: The header, with no line end.
        """
        return self._comment(path, self.THREE_WAY_TEXT)

    def parse(self, path: str, text: str) -> Override:
        """Turn the text of an override file into an override.

        Args:
            path (str): The target path.
            text (str): The text of the override file.

        Returns:
            Override: An extend or three-way override when the first line is its header, a replace one otherwise.

        Raises:
            SEOverrideInvalid: If the override is not valid.
        """
        unmarked = text[1:] if text.startswith("﻿") else text
        normalised = unmarked.replace("\r\n", "\n").replace("\r", "\n")
        first, separator, rest = normalised.partition("\n")
        try:
            if first.rstrip() == self.header(path):
                self.logger.debug("The override of %s extends its target.", path)
                return Override(path=path, mode=OverrideMode.EXTEND, content=rest if separator else "")
            if first.rstrip() == self.three_way_header(path):
                self.logger.debug("The override of %s is merged three ways.", path)
                return Override(path=path, mode=OverrideMode.THREE_WAY, content=rest if separator else "")
            self.logger.debug("The override of %s replaces its target.", path)
            return Override(path=path, mode=OverrideMode.REPLACE, content=normalised)
        except SEInvalidOverrideException as error:
            self.logger.error("The override of %s is not a valid override: %s.", path, type(error).__name__)
            raise self._invalid(
                path, "is not a valid override", "Fix the path or the content of the override."
            ) from error

    def merge_override(self, generated: str, override: Override) -> str:
        """Merge an override into the generated text of its target.

        Args:
            generated (str): The generated text.
            override (Override): The override.

        Returns:
            str: The text to write.

        Raises:
            SEOverrideInvalid: If a structured text cannot be parsed or extended.
        """
        target = self.target_format(override.path)
        self.logger.debug("Merging the override of %s as %s.", override.path, target.value)
        match override.mode:
            case OverrideMode.REPLACE | OverrideMode.THREE_WAY:
                return self._replace(override, target)
            case OverrideMode.EXTEND:
                match target:
                    case OverrideFormat.JSON:
                        return self._merge_json(generated, override)
                    case OverrideFormat.YAML:
                        return self._merge_yaml(generated, override)
                    case OverrideFormat.TEXT:
                        return self._merge_text(generated, override)
