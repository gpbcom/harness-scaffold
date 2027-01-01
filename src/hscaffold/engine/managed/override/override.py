from __future__ import annotations

# Standard library imports
import json
import tomllib
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, FrozenSet, Iterable, List, Mapping, MutableMapping, Optional, Tuple

# Third-party imports
import tomlkit
import yaml
from pydantic import JsonValue
from tomlkit.exceptions import TOMLKitError
from tomlkit.items import AoT, Array, InlineTable, Item

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.engine.managed.override.enums import OverrideFormat, OverrideMode
from hscaffold.model.engine.managed.override.exception import SEInvalidOverrideException
from hscaffold.model.engine.managed.override.override import Override
from hscaffold.model.engine.managed.override.report import OverrideReport


class OverrideFolder:
    """The overrides folder of a scope, merged into the render at every generation and never written.

    Attributes:
        DEFAULT_FOLDER (ClassVar[str]): The overrides folder, relative to the scope root.
        HEADER_TEXT (ClassVar[str]): The text of the header that makes an override extend its target.
        THREE_WAY_TEXT (ClassVar[str]): The text of the header that makes an override merge three ways.
        JSON_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes of the JSON targets.
        YAML_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes of the YAML targets.
        TOML_SUFFIXES (ClassVar[FrozenSet[str]]): The suffixes of the TOML targets.
        STYLES_SECTION (ClassVar[str]): The section of ``app.yaml`` with the comment style of formats of no language.
        TEAM_OWNED_CAUSE (ClassVar[str]): The cause of the refusal of an override of a team-owned file.
        TEAM_OWNED_ACTION (ClassVar[str]): What the team does instead of overriding its own file.
        NEUTRAL_FOLDERS (ClassVar[Tuple[str, ...]]): The first folders of the overrides of the neutral source.
        root (Path): The root of the scope.
        team_owned (FrozenSet[str]): The team-owned paths of the scope, with ``/`` separators.
        path (Path): The overrides folder.
        styles (Dict[str, CommentStyle]): The comment style of each suffix the language packs gave, which win.
        app_config (AppConfigFile): The reader of ``app.yaml``, where the general styles are.
        general (Dict[str, CommentStyle]): The general styles, read on first use.
        logger (Logger): The logger of the folder.

    Notes:
        - **This class only reads**: it never writes, moves or deletes a file.
        - **The content of an override is never logged**, only paths and type names.
        - **A suffix with the wrong comment style makes its extend header unread, so the override replaces the file**:
          give the styles the language packs declare.
        - The same inputs give the same bytes.
        - An extended TOML target keeps the generated text's comments and key order, and a merge that does not read
          back with ``tomllib`` to the merged data is refused.
        - An override under a folder of ``NEUTRAL_FOLDERS`` applies to the neutral source, never to a tool's file:
          ``read`` reads it, but it is no target, no orphan and is left out of ``merge_all``.
    """

    DEFAULT_FOLDER: ClassVar[str] = ".hscaffold/overrides"
    HEADER_TEXT: ClassVar[str] = "hscaffold-override: extend"
    THREE_WAY_TEXT: ClassVar[str] = "hscaffold-override: three-way"
    JSON_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".json"})
    YAML_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".yaml", ".yml"})
    TOML_SUFFIXES: ClassVar[FrozenSet[str]] = frozenset({".toml"})
    STYLES_SECTION: ClassVar[str] = "comment-styles"
    TEAM_OWNED_CAUSE: ClassVar[str] = "The override of {path} targets a team-owned file."
    TEAM_OWNED_ACTION: ClassVar[str] = (
        "The team edits its own file directly: move the change into {path} and remove the override."
    )
    NEUTRAL_FOLDERS: ClassVar[Tuple[str, ...]] = ("agent", "skill")

    def __init__(
        self,
        root: Path,
        folder: Optional[str] = None,
        comment_styles: Optional[Mapping[str, CommentStyle]] = None,
        app_config: Optional[AppConfigFile] = None,
        team_owned: Optional[Iterable[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the overrides folder of a scope.

        Args:
            root (Path): The root of the scope.
            folder (Optional[str]): The overrides folder relative to the root, the default one when empty.
            comment_styles (Optional[Mapping[str, CommentStyle]]): The styles of the language packs, by suffix.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            team_owned (Optional[Iterable[str]]): The team-owned paths of the scope, none by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.path = root / (folder or self.DEFAULT_FOLDER)
        self.app_config = app_config if app_config else AppConfigFile()
        self.styles: Dict[str, CommentStyle] = dict(comment_styles or {})
        self.general: Dict[str, CommentStyle] = {}
        self.team_owned: FrozenSet[str] = frozenset(self._normalise(path) for path in team_owned or ())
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

    def _style(self, suffix: str) -> CommentStyle:
        """Give the comment style of a suffix: the packs' first, then the general ones, else ``#``.

        Args:
            suffix (str): The lower-cased suffix, with its dot.

        Returns:
            CommentStyle: The style of the suffix.

        Raises:
            SEOverrideInvalid: If a general style is needed and ``app.yaml`` cannot give it.
        """
        if suffix in self.styles:
            return self.styles[suffix]
        if not self.general:
            try:
                section = self.app_config.section(self.STYLES_SECTION)
                items = section.items() if isinstance(section, dict) else []
                self.general = {key: CommentStyle(str(value)) for key, value in items}
            except (SEAppConfigUnreadable, SEAppConfigSectionMissing, ValueError) as error:
                self.logger.error("Cannot read the comment styles: %s.", type(error).__name__)
                raise SEOverrideInvalid(
                    f"The comment styles of {self.app_config.path} are unreadable.",
                    "Reinstall the engine, as the file is part of it.",
                ) from error
        return self.general.get(suffix, CommentStyle.HASH)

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

    def _load_toml(self, path: str, text: str) -> Dict[str, JsonValue]:
        """Parse a TOML text.

        Args:
            path (str): The target path, for the error.
            text (str): The text to parse.

        Returns:
            Dict[str, JsonValue]: The parsed table.

        Raises:
            SEOverrideInvalid: If the text is not valid TOML.
        """
        try:
            value: Dict[str, JsonValue] = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            self.logger.error("The override of %s %s.", path, "is not valid TOML")
            raise self._invalid(path, "is not valid TOML", "Fix the TOML of the override or of its target.") from error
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

    def _append_toml(self, table: MutableMapping[str, Item], key: str, items: List[JsonValue]) -> None:
        """Append items to an array or an array of tables of a ``tomlkit`` table, in place.

        Args:
            table (MutableMapping[str, Item]): The table that holds the array.
            key (str): The key of the array.
            items (List[JsonValue]): The override's items, as plain data.
        """
        current = table[key]
        self.logger.debug("Appending %d items to the array %s.", len(items), key)
        if isinstance(current, AoT):
            mappings = [item for item in items if isinstance(item, dict)]
            if len(mappings) == len(items):
                for mapping in mappings:
                    entry = tomlkit.table()
                    entry.update(mapping)
                    current.append(entry)
            else:
                mixed = tomlkit.item([*current.unwrap(), *items])
                del table[key]
                table[key] = mixed
        elif isinstance(current, Array):
            for item in items:
                current.append(item)

    def _merge_toml_table(
        self,
        table: MutableMapping[str, Item],
        override: MutableMapping[str, Item],
        plain: Dict[str, JsonValue],
    ) -> None:
        """Merge the override's table into a table of the generated document, in place.

        Args:
            table (MutableMapping[str, Item]): The table of the generated document.
            override (MutableMapping[str, Item]): The same table of the override's document.
            plain (Dict[str, JsonValue]): The override's table as plain data.

        Notes:
            - A key that changes between a table and another value is added anew, so that ``tomlkit`` writes it where
              it belongs.
        """
        self.logger.debug("Merging %d override keys into a TOML table.", len(plain))
        for key, value in plain.items():
            current = table.get(key)
            if isinstance(current, dict) and isinstance(value, dict):
                self._merge_toml_table(current, override[key], value)
            elif isinstance(current, list) and isinstance(value, list):
                self._append_toml(table, key, value)
            else:
                if isinstance(current, (dict, AoT)) or isinstance(override[key], (dict, AoT)):
                    table.pop(key, None)
                if isinstance(table, InlineTable):
                    table.update({key: value})
                else:
                    table[key] = override[key]

    def _canonical(self, data: Dict[str, JsonValue]) -> str:
        """Write some data in one form, so that two equal documents compare equal whatever their key order.

        Args:
            data (Dict[str, JsonValue]): The data of a TOML document.

        Returns:
            str: The canonical JSON, a date written as its text.
        """
        return json.dumps(data, sort_keys=True, default=str)

    def _merge_toml(self, generated: str, override: Override) -> str:
        """Extend a TOML target, keeping the comments and the order of the generated text.

        Args:
            generated (str): The generated text.
            override (Override): The override.

        Returns:
            str: The merged TOML, ending with one line feed.

        Raises:
            SEOverrideInvalid: If a text is not TOML, or the two cannot be merged into TOML that reads back.
        """
        self.logger.debug("Extending the TOML target %s.", override.path)
        left = self._load_toml(override.path, generated)
        right = self._load_toml(override.path, override.content)
        expected = self._canonical(self._deep_merge(left, right))
        problem = "cannot be merged into the generated TOML"
        action = "Write the tables and arrays of the override as the generated file writes them."
        try:
            document = tomlkit.parse(generated)
            self._merge_toml_table(document, tomlkit.parse(override.content), right)
            text = tomlkit.dumps(document).rstrip("\n") + "\n"
            merged = self._canonical(tomllib.loads(text))
        except (TOMLKitError, tomllib.TOMLDecodeError, ValueError) as error:
            self.logger.error("The override of %s %s: %s.", override.path, problem, type(error).__name__)
            raise self._invalid(override.path, problem, action) from error
        if merged != expected:
            self.logger.error("The override of %s %s.", override.path, problem)
            raise self._invalid(override.path, problem, action)
        return text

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
        style = self._style(suffix)
        self.logger.debug("Choosing the header of a target with the suffix %r, style %s.", suffix, style.value)
        match style:
            case CommentStyle.HASH:
                return f"# {text}"
            case CommentStyle.MARKUP:
                return f"<!-- {text} -->"
            case CommentStyle.SLASH:
                return f"// {text}"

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
            case OverrideFormat.TOML:
                self._load_toml(override.path, override.content)
            case OverrideFormat.TEXT:
                self.logger.debug("Replacing a text target %s.", override.path)
        return override.content

    def _normalise(self, target: str) -> str:
        """Read a backslash as a slash.

        Args:
            target (str): The target path.

        Returns:
            str: The path with ``/`` separators.
        """
        return target.replace("\\", "/")

    def _escapes(self, target: str) -> SEOverrideInvalid:
        """Build the error of a target that leaves the overrides folder.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            SEOverrideInvalid: The error to raise.
        """
        return SEOverrideInvalid(
            f"The override of {target} leaves the overrides folder.",
            "Use a path inside the overrides folder, with no '..' segment.",
        )

    def _locate(self, target: str) -> Path:
        """Return the file of an override, checked to stay inside the folder.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            Path: The path of the override file, which may not exist.

        Raises:
            SEOverrideInvalid: If the target is absolute, holds a ``..`` segment or resolves outside the folder.
        """
        self.logger.debug("Locating the override of %s.", target)
        posix = PurePosixPath(target)
        if posix.is_absolute() or PurePosixPath(target.replace(":", "/", 1)).is_absolute() or ".." in posix.parts:
            self.logger.error("The override of %s leaves the overrides folder.", target)
            raise self._escapes(target)
        file = self.path / target
        try:
            inside = file.resolve().is_relative_to(self.path.resolve())
        except (OSError, RuntimeError) as error:
            self.logger.error("Cannot resolve the override of %s: %s.", target, type(error).__name__)
            raise SEOverrideInvalid(
                f"The override of {target} cannot be read.",
                "Check that the path of the override is a file that you may read.",
            ) from error
        if not inside:
            self.logger.error("The override of %s leaves the overrides folder.", target)
            raise self._escapes(target)
        return file

    def _files(self) -> List[str]:
        """List every file of the overrides folder, the neutral ones included.

        Returns:
            List[str]: The paths relative to the folder, with ``/`` separators, sorted.
        """
        if not self.path.is_dir():
            self.logger.debug("The overrides folder %s does not exist.", self.path)
            return []
        found = sorted(file.relative_to(self.path).as_posix() for file in self.path.rglob("*") if file.is_file())
        self.logger.debug("Found %d override files.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def target_format(self, path: str) -> OverrideFormat:
        """Choose the format of a target from its suffix.

        Args:
            path (str): The target path.

        Returns:
            OverrideFormat: JSON, YAML, TOML or TEXT.
        """
        suffix = self._suffix(path)
        self.logger.debug("Choosing the format of a target with the suffix %r.", suffix)
        if suffix in self.JSON_SUFFIXES:
            return OverrideFormat.JSON
        if suffix in self.YAML_SUFFIXES:
            return OverrideFormat.YAML
        if suffix in self.TOML_SUFFIXES:
            return OverrideFormat.TOML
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
                    case OverrideFormat.TOML:
                        return self._merge_toml(generated, override)
                    case OverrideFormat.TEXT:
                        return self._merge_text(generated, override)

    def is_neutral(self, target: str) -> bool:
        """Tell whether a target is an override of the neutral source.

        Args:
            target (str): The target path, a backslash read as ``/``.

        Returns:
            bool: ``True`` when its first folder is in ``NEUTRAL_FOLDERS``.
        """
        return PurePosixPath(self._normalise(target)).parts[:1] in [(name,) for name in self.NEUTRAL_FOLDERS]

    def targets(self) -> List[str]:
        """List the target of every override of a tool's file.

        Returns:
            List[str]: The paths relative to the folder, with ``/`` separators, sorted, never a neutral one.
        """
        found = [target for target in self._files() if not self.is_neutral(target)]
        self.logger.debug("Found %d override targets.", len(found))
        return found

    def neutral_targets(self) -> List[str]:
        """List the overrides of the neutral source.

        Returns:
            List[str]: The paths relative to the folder, with ``/`` separators, sorted.
        """
        found = [target for target in self._files() if self.is_neutral(target)]
        self.logger.debug("Found %d neutral overrides.", len(found))
        return found

    def read(self, target: str) -> Optional[Override]:
        """Read the override of a managed file.

        Args:
            target (str): The managed file's path relative to the scope root, a backslash read as ``/``.

        Returns:
            Optional[Override]: The override, or None when no file exists for the target.

        Raises:
            SEOverrideInvalid: If the target leaves the folder or is a team-owned file with an override, or the file
                cannot be read, is not UTF-8 or is invalid.
        """
        target = self._normalise(target)
        file = self._locate(target)
        if not file.exists():
            self.logger.debug("No override for %s.", target)
            return None
        if target in self.team_owned:
            self.logger.error("The override of %s targets a team-owned file.", target)
            raise SEOverrideInvalid(
                self.TEAM_OWNED_CAUSE.format(path=target), self.TEAM_OWNED_ACTION.format(path=target)
            )
        try:
            text = file.read_bytes().decode("utf-8")
        except UnicodeDecodeError as error:
            self.logger.error("The override of %s is not valid UTF-8.", target)
            raise SEOverrideInvalid(
                f"The override of {target} is not valid UTF-8.",
                "Save the override as UTF-8.",
            ) from error
        except OSError as error:
            self.logger.error("Cannot read the override of %s: %s.", target, type(error).__name__)
            raise SEOverrideInvalid(
                f"The override of {target} cannot be read.",
                "Check that the path of the override is a file that you may read.",
            ) from error
        self.logger.debug("Read the override of %s.", target)
        return self.parse(target, text)

    def refused(self) -> List[str]:
        """List the overrides whose target is a team-owned file.

        Returns:
            List[str]: The refused targets, sorted. Nothing is deleted.
        """
        found = [target for target in self.targets() if target in self.team_owned]
        self.logger.debug("Found %d refused overrides.", len(found))
        return found

    def orphans(self, generated: Iterable[str]) -> List[str]:
        """List the overrides whose target is not generated.

        Args:
            generated (Iterable[str]): The paths of the generated files.

        Returns:
            List[str]: The orphan targets, sorted, never a team-owned one. Nothing is deleted.
        """
        known = {self._normalise(path) for path in generated} | self.team_owned
        found = [target for target in self.targets() if target not in known]
        self.logger.debug("Found %d orphan overrides.", len(found))
        return found

    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport:
        """Merge the overrides into a generation.

        Args:
            rendered (Mapping[str, str]): The rendered text of each generated target path.

        Returns:
            OverrideReport: The texts to write, the applied and skipped paths and the orphans.
        """
        merged: Dict[str, str] = {}
        applied: List[str] = []
        skipped: Dict[str, str] = {}
        for path in sorted(rendered):
            try:
                override = None if self.is_neutral(path) else self.read(path)
                if override is None:
                    merged[path] = rendered[path]
                    continue
                merged[path] = self.merge_override(rendered[path], override)
                applied.append(path)
            except SEOverrideInvalid as error:
                self.logger.warning("Skipped the override of %s: %s", path, error.cause)
                skipped[path] = error.cause
        orphans = self.orphans(rendered)
        self.logger.info(
            "Merged overrides: %d applied, %d skipped, %d orphans.", len(applied), len(skipped), len(orphans)
        )
        return OverrideReport(
            merged=[TextEntry(key=path, value=text) for path, text in merged.items()],
            applied=applied,
            skipped=[TextEntry(key=path, value=cause) for path, cause in skipped.items()],
            orphans=orphans,
        )
