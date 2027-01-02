from __future__ import annotations

# Standard library imports
import json
import tomllib
from abc import ABC
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction


class SettingReader(ABC):
    """The reading of one AI coding tool's settings and hook files, shared by every adapter.

    Attributes:
        TOOL_ID (ClassVar[str]): The id of the adapter, set by each subclass.
        SETTING_PATHS (ClassVar[Tuple[str, ...]]): The files and folders, relative to the project root, with ``/``.
        FILE_SUFFIXES (ClassVar[Tuple[str, ...]]): The lower-case suffixes of the files a folder is expanded to.
        DENY_LISTS (ClassVar[Tuple[str, ...]]): The key paths of lists of denied actions.
        DENY_MAPS (ClassVar[Tuple[str, ...]]): The key paths of tables whose leaves may equal ``DENY_VALUE``.
        DENY_VALUE (ClassVar[str]): The value of a leaf that denies its action.
        HOOK_PATHS (ClassVar[Tuple[str, ...]]): The key paths of hook commands.
        DENY_TEXT (ClassVar[str]): The text of the instruction of a denied action.
        HOOK_TEXT (ClassVar[str]): The text of the instruction of a hook.
        logger (Logger): Logger of the reader.

    Notes:
        - In a key path, segments are separated by ``.``. A segment ``*`` matches every key of a table, in file order.
          A segment ending in ``[]`` takes each item of the list under that key. The event of a hook is the key the
          first ``*`` of its key path matched.
        - **The reader opens no file, executes nothing and never logs a value**: it lists paths and reads the text it
          is given with ``json`` or ``tomllib``.
    """

    TOOL_ID: ClassVar[str]
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".json", ".toml")
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()
    DENY_VALUE: ClassVar[str] = "deny"
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()
    DENY_TEXT: ClassVar[str] = "Deny {action}."
    HOOK_TEXT: ClassVar[str] = "Run {command} on {event}."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, the module's own when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, suffix: str, text: str) -> Optional[Dict[str, JsonValue]]:
        """Parse the text of a settings file.

        Args:
            suffix (str): The lower-case suffix of the file.
            text (str): The text, with a line feed as the only line end.

        Returns:
            Optional[Dict[str, JsonValue]]: The top table, ``None`` for another suffix, for text that does not parse or
                for a top level that is no table.
        """
        try:
            match suffix:
                case ".json":
                    data = json.loads(text)
                case ".toml":
                    data = tomllib.loads(text)
                case _:
                    self.logger.debug("A settings file of another format is not read.")
                    return None
        except (ValueError, RecursionError) as error:
            self.logger.warning("A settings file does not parse: %s.", type(error).__name__)
            return None
        if not isinstance(data, dict):
            self.logger.debug("A settings file holds no table.")
            return None
        return data

    def _matches(self, data: Dict[str, JsonValue], key_path: str) -> List[Tuple[str, JsonValue]]:
        """Find the values a key path leads to.

        Args:
            data (Dict[str, JsonValue]): The top table of a file.
            key_path (str): The key path.

        Returns:
            List[Tuple[str, JsonValue]]: Each value in file order, after the key the first ``*`` matched, ``""`` for a
                path with none.
        """
        found: List[Tuple[Optional[str], JsonValue]] = [(None, data)]
        for segment in key_path.split("."):
            name = segment.removesuffix("[]")
            below: List[Tuple[Optional[str], JsonValue]] = []
            for event, node in found:
                if not isinstance(node, dict):
                    continue
                for key in node if name == "*" else [name]:
                    if key not in node:
                        continue
                    matched = key if event is None and name == "*" else event
                    child = node[key]
                    if not segment.endswith("[]"):
                        below.append((matched, child))
                    elif isinstance(child, list):
                        below.extend((matched, item) for item in child)
            found = below
        self.logger.debug("A key path leads to %d values.", len(found))
        return [(event or "", value) for event, value in found]

    def _denied(self, table: JsonValue) -> List[Tuple[str, str]]:
        """Find the leaves of a table that deny their action.

        Args:
            table (JsonValue): The value a key path of ``DENY_MAPS`` leads to.

        Returns:
            List[Tuple[str, str]]: The action and the raw value of each denying leaf, in file order.

        Notes:
            - The walk keeps its own stack, so that a deeply nested table never exhausts the recursion limit.
        """
        found: List[Tuple[str, str]] = []
        pending: List[Tuple[Tuple[str, ...], JsonValue]] = [((), table)]
        while pending:
            keys, node = pending.pop()
            if isinstance(node, dict):
                pending.extend(((*keys, key), child) for key, child in reversed(node.items()))
            elif keys and isinstance(node, str) and node.strip() == self.DENY_VALUE:
                found.append((" ".join(keys), node))
        self.logger.debug("A table denies %d actions.", len(found))
        return found

    def _position_of(self, suffix: str, text: str, value: str, offset: int) -> Optional[Tuple[int, int]]:
        """Find where a file writes a value.

        Args:
            suffix (str): The lower-case suffix of the file.
            text (str): The text of the file.
            value (str): The raw value.
            offset (int): The index of the first character to search.

        Returns:
            Optional[Tuple[int, int]]: The index of the first character and the index after the last one of the value
                as written, ``None`` when the text from ``offset`` does not hold the value.
        """
        written = [json.dumps(value)] if suffix == ".json" else [f'"{value}"', f"'{value}'"]
        for form in (*written, value):
            position = text.find(form, offset)
            if position >= 0:
                return position, position + len(form)
        self.logger.debug("A value is not found from character %d.", offset)
        return None

    def _located(self, path: str, text: str, entries: List[Tuple[str, str, List[str]]]) -> List[ToolInstruction]:
        """Turn the values of one key path into instructions that cite their lines.

        Args:
            path (str): The path of the file.
            text (str): The text of the file, with a line feed as the only line end.
            entries (List[Tuple[str, str, List[str]]]): The raw value, text and enforcers of each instruction, in file
                order.

        Returns:
            List[ToolInstruction]: One instruction per entry, on line 1 when its value is not found.

        Notes:
            - Each value is searched after the end of the one before it, so that several values of one line each cite
              it and two equal values cite their own lines.
        """
        suffix = Path(path).suffix.lower()
        found: List[ToolInstruction] = []
        offset = 0
        for value, instruction_text, enforcers in entries:
            span = self._position_of(suffix, text, value, offset)
            line = 1
            if span is not None:
                line = text.count("\n", 0, span[0]) + 1
                offset = span[1]
            found.append(
                ToolInstruction(
                    path=path,
                    read_by=self.TOOL_ID,
                    kind=InstructionKind.RULE,
                    line_start=line,
                    line_end=line,
                    text=instruction_text,
                    enforcers=enforcers,
                )
            )
        self.logger.debug("Located %d instructions.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def setting_files(self, root: Path) -> List[Path]:
        """List the settings and hook files of the tool in a project.

        Args:
            root (Path): The project root.

        Returns:
            List[Path]: The existing files in the order of ``SETTING_PATHS``, a folder replaced by its direct files of
                ``FILE_SUFFIXES`` sorted by name, a missing entry dropped, each path once.
        """
        kept: List[Path] = []
        for entry in self.SETTING_PATHS:
            path = root / entry
            if path.is_file():
                kept.append(path)
            elif path.is_dir():
                inside = [p for p in path.glob("*") if p.is_file() and p.suffix.lower() in self.FILE_SUFFIXES]
                kept.extend(sorted(inside, key=lambda p: p.name))
        unique = list(dict.fromkeys(kept))
        self.logger.debug("Listed %d settings files of %s.", len(unique), self.TOOL_ID)
        return unique

    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]:
        """Read the denied actions and the hooks of a settings file.

        Args:
            path (str): The path of the file, relative to the project root.
            text (str): The text of the file.

        Returns:
            Optional[List[ToolInstruction]]: The rules sorted by line, ``None`` when the text cannot be read as the
                settings of its suffix.
        """
        normalised = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
        data = self._parse(Path(path).suffix.lower(), normalised)
        if data is None:
            return None
        found: List[ToolInstruction] = []
        denied: List[Tuple[str, str, List[str]]]
        for key_path in self.DENY_LISTS:
            denied = [
                (value, self.DENY_TEXT.format(action=value.strip()), [])
                for _, value in self._matches(data, key_path)
                if isinstance(value, str) and value.strip()
            ]
            found.extend(self._located(path, normalised, denied))
        for key_path in self.DENY_MAPS:
            denied = [
                (value, self.DENY_TEXT.format(action=action), [])
                for _, table in self._matches(data, key_path)
                for action, value in self._denied(table)
            ]
            found.extend(self._located(path, normalised, denied))
        for key_path in self.HOOK_PATHS:
            hooks = [
                (value, self.HOOK_TEXT.format(command=value.strip(), event=event), [value.strip()])
                for event, value in self._matches(data, key_path)
                if isinstance(value, str) and value.strip()
            ]
            found.extend(self._located(path, normalised, hooks))
        self.logger.debug("Read %d rules in a settings file of %s.", len(found), self.TOOL_ID)
        return sorted(found, key=lambda instruction: instruction.line_start)
