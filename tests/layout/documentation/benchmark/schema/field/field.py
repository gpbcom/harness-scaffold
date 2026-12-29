from __future__ import annotations

# Standard library imports
import datetime
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.benchmark.data.source import Source


class YamlFields:
    """The checks of raw YAML values, written once for every reader of the benchmark data (REQ-T11-10).

    Attributes:
        SCHEMES (ClassVar[Tuple[str, ...]]): The starts a source address may have.
    """

    SCHEMES: ClassVar[Tuple[str, ...]] = ("http://", "https://")

    ############################
    # Publicly Exposed Methods #
    ############################

    def mapping(
        self, value: JsonValue, path: str, required: Tuple[str, ...], optional: Tuple[str, ...] = ()
    ) -> Dict[str, JsonValue]:
        """Check that a value is a mapping with the keys of its format.

        Args:
            value (JsonValue): The raw value.
            path (str): The key path of the value, empty for the whole file.
            required (Tuple[str, ...]): The keys it must hold.
            optional (Tuple[str, ...]): The keys it may hold.

        Returns:
            Dict[str, JsonValue]: The mapping.

        Raises:
            ValueError: If it is no mapping, holds an unknown key or misses a required one.
        """
        where = path or "benchmark"
        if not isinstance(value, dict):
            raise ValueError(f"Invalid {where}: {value!r}. Must be a mapping.")
        unknown = [key for key in value if key not in required + optional]
        if unknown:
            raise ValueError(f"Invalid {where}: unknown key {unknown[0]!r}. Must be one of the keys of the format.")
        missing = [key for key in required if key not in value]
        if missing:
            raise ValueError(f"Invalid {where}: missing key {missing[0]!r}. Must hold it.")
        return value

    def items(self, value: JsonValue, path: str) -> List[JsonValue]:
        """Check that a value is a list.

        Args:
            value (JsonValue): The raw value.
            path (str): The key path of the value.

        Returns:
            List[JsonValue]: The list.

        Raises:
            ValueError: If it is no list.
        """
        if not isinstance(value, list):
            raise ValueError(f"Invalid {path}: {value!r}. Must be a list.")
        return value

    def text(self, value: JsonValue, path: str) -> str:
        """Check that a value is a string that is not empty.

        Args:
            value (JsonValue): The raw value.
            path (str): The key path of the value.

        Returns:
            str: The string, stripped.

        Raises:
            ValueError: If it is no string or it is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid {path}: {value!r}. Must be a string that is not empty.")
        return value.strip()

    def texts(self, value: JsonValue, path: str) -> List[str]:
        """Check that a value is a list of strings that is not empty.

        Args:
            value (JsonValue): The raw value.
            path (str): The key path of the value.

        Returns:
            List[str]: The strings, stripped, in their order.

        Raises:
            ValueError: If it is no list, it is empty, or an item is no string or an empty one.
        """
        rows = self.items(value, path)
        if not rows:
            raise ValueError(
                f"Invalid {path}: {rows!r}. "  # noqa: E501
                "Must hold at least one text."
            )
        return [self.text(item, f"{path}[{index}]") for index, item in enumerate(rows)]

    def optional_text(self, row: Dict[str, JsonValue], key: str, path: str) -> Optional[str]:
        """Read a string that may be left out.

        Args:
            row (Dict[str, JsonValue]): The mapping.
            key (str): The key.
            path (str): The key path of the mapping.

        Returns:
            Optional[str]: The string, ``None`` when the key is absent.

        Raises:
            ValueError: If the key holds no string or an empty one.
        """
        return self.text(row[key], f"{path}.{key}") if key in row else None

    def flag(self, row: Dict[str, JsonValue], key: str, path: str, default: bool) -> bool:
        """Read a boolean that may be left out.

        Args:
            row (Dict[str, JsonValue]): The mapping.
            key (str): The key.
            path (str): The key path of the mapping.
            default (bool): The value of an absent key.

        Returns:
            bool: The boolean.

        Raises:
            ValueError: If the key holds no boolean.
        """
        value = row.get(key, default)
        if not isinstance(value, bool):
            raise ValueError(f"Invalid {path}.{key}: {value!r}. Must be true or false.")
        return value

    def date(self, value: Union[JsonValue, datetime.date], path: str) -> datetime.date:
        """Check that a value is a YAML date.

        Args:
            value (Union[JsonValue, datetime.date]): The raw value.
            path (str): The key path of the value.

        Returns:
            datetime.date: The date.

        Raises:
            ValueError: If it is no date, or it is a date with a time.
        """
        if not isinstance(value, datetime.date) or isinstance(value, datetime.datetime):
            raise ValueError(f"Invalid {path}: {value!r}. Must be a date such as 2026-01-31.")
        return value

    def known(self, value: JsonValue, known: List[str], path: str) -> str:
        """Check that a value names a known id.

        Args:
            value (JsonValue): The raw value.
            known (List[str]): The ids it may name.
            path (str): The key path of the value.

        Returns:
            str: The id.

        Raises:
            ValueError: If it names none of them.
        """
        identifier = self.text(value, path)
        if identifier not in known:
            raise ValueError(f"Invalid {path}: {identifier!r}. Must be one of {', '.join(known)}.")
        return identifier

    def unused(self, identifier: str, used: List[str], path: str) -> str:
        """Check that an id is not taken yet.

        Args:
            identifier (str): The id.
            used (List[str]): The ids already read.
            path (str): The key path of the id.

        Returns:
            str: The id.

        Raises:
            ValueError: If the id is already taken.
        """
        if identifier in used:
            raise ValueError(f"Invalid {path}: {identifier!r}. Must be unique.")
        return identifier

    def sources(self, row: Dict[str, JsonValue], path: str) -> List[Source]:
        """Read the sources of a row.

        Args:
            row (Dict[str, JsonValue]): The mapping that holds them.
            path (str): The key path of the mapping.

        Returns:
            List[Source]: The sources, empty when the key is absent.

        Raises:
            ValueError: If a source breaks the format.
        """
        sources: List[Source] = []
        for index, item in enumerate(self.items(row.get("sources", []), f"{path}.sources")):
            where = f"{path}.sources[{index}]"
            source = self.mapping(item, where, ("url",), ("read", "vendor"))
            url = self.text(source["url"], f"{where}.url")
            if not url.startswith(self.SCHEMES):
                raise ValueError(f"Invalid {where}.url: {url!r}. Must start with http:// or https://.")
            read = self.date(source["read"], f"{where}.read") if "read" in source else None
            sources.append(Source(url=url, read=read, vendor=self.flag(source, "vendor", where, False)))
        return sources
