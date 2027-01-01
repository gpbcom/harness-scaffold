from __future__ import annotations

# Standard library imports
from pathlib import PurePosixPath
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.config.company.exception import (
    SECompanyConfigInvalidLocked,
    SECompanyConfigInvalidName,
    SECompanyConfigInvalidOverrides,
    SECompanyConfigInvalidSettings,
    SECompanyConfigInvalidSource,
)
from hscaffold.model.core.config.company.reference.exception import SEInvalidCompanyReferenceException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry


class CompanyConfig(BaseModel):
    """The company configuration a project extends, as read from the pack store.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        FILE_NAME (ClassVar[str]): The name of the file of the company repository that holds the settings.
        OVERRIDES_FOLDER (ClassVar[str]): The folder of the company repository that holds its overrides.
        LOCKED_KEY (ClassVar[str]): The key of the file that lists the locked key paths.
        SHARED_KEYS (ClassVar[Tuple[str, ...]]): The keys of ``harness.yaml`` a company may set or lock.
        source (str): The ``extends`` text the configuration was read for.
        name (str): The name of its pin in the lock.
        settings (List[JsonEntry]): The shared keys the company sets, each once, in the order they were read.
        locked (List[str]): The dotted key paths the project may not set.
        overrides (Optional[str]): The POSIX path, relative to the project root, of the company's overrides folder
            in the pack store.

    Notes:
        - The list of shared keys is a ``ClassVar`` and not a catalogue, because ``conf/app.yaml`` was held by other
          tickets when the model was written.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    FILE_NAME: ClassVar[str] = "harness.yaml"
    OVERRIDES_FOLDER: ClassVar[str] = "overrides"
    LOCKED_KEY: ClassVar[str] = "locked"
    SHARED_KEYS: ClassVar[Tuple[str, ...]] = ("board", "orchestrator", "packs", "qa", "release", "rules", "specs")

    source: str = Field(description="The extends text the configuration was read for, <git-url>@<exact version>.")
    name: str = Field(description="The name of the configuration's pin in the lock.")
    settings: List[JsonEntry] = Field(default_factory=list, description="The shared keys the company sets.")
    locked: List[str] = Field(default_factory=list, description="The dotted key paths the project may not set.")
    overrides: Optional[str] = Field(
        default=None, description="The company's overrides folder, a POSIX path relative to the project root."
    )

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a company reference text.

        Args:
            value (JsonValue): The raw source.

        Returns:
            str: The text of the reference.

        Raises:
            SECompanyConfigInvalidSource: If the value is no ``<url>@<exact version>`` text.
        """
        action = "Must be <git-url>@<exact version>, never a range or latest."
        if not isinstance(value, str):
            raise SECompanyConfigInvalidSource(f"Invalid source: a {type(value).__name__}.", action)
        try:
            return CompanyReference.model_validate(value).text
        except SEInvalidCompanyReferenceException as error:
            shown = "the value is not quoted" if CompanyReference.SEPARATOR in value else repr(value)
            raise SECompanyConfigInvalidSource(f"Invalid source: {shown}.", action) from error

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SECompanyConfigInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECompanyConfigInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("settings", mode="before")
    def validate_settings(cls, value: Union[JsonValue, List[JsonEntry]]) -> List[JsonEntry]:
        """Check that the settings hold shared keys only, each once.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw settings: a mapping of keys to values, or a list of
                entries or of their mappings.

        Returns:
            List[JsonEntry]: The entries in the order given, empty for ``None``.

        Raises:
            SECompanyConfigInvalidSettings: If the value is neither, an item is no entry, or a key is not shared or
                is given twice.

        Notes:
            - **No value of the settings is quoted**, since a refused one may be a credential. The causes are dropped
              for the same reason.
        """
        if value is None:
            return []
        shape = "Must be a mapping, or a list of entries with a key and a JSON value."
        if not isinstance(value, (dict, list)):
            raise SECompanyConfigInvalidSettings(f"Invalid settings: a {type(value).__name__}.", shape)
        items = [{"key": key, "value": item} for key, item in value.items()] if isinstance(value, dict) else value
        entries: Dict[str, JsonEntry] = {}
        for item in items:
            if not isinstance(item, (dict, JsonEntry)):
                raise SECompanyConfigInvalidSettings(f"Invalid settings: an item is a {type(item).__name__}.", shape)
            key = item.key if isinstance(item, JsonEntry) else item.get("key")
            if key not in cls.SHARED_KEYS:
                shown = repr(key) if isinstance(key, str) else f"a {type(key).__name__}"
                raise SECompanyConfigInvalidSettings(
                    f"Invalid key: {shown}.", f"Must be one of {', '.join(cls.SHARED_KEYS)}."
                )
            if key in entries:
                raise SECompanyConfigInvalidSettings(f"Invalid key: {key!r} is given twice.", "Give each key once.")
            try:
                entries[key] = JsonEntry.model_validate(item)
            except (ValidationError, SEInvalidJsonEntryException):
                raise SECompanyConfigInvalidSettings(f"Invalid settings: the entry {key!r}.", shape) from None
        return list(entries.values())

    @field_serializer("settings")
    def serialize_settings(self, settings: List[JsonEntry]) -> Dict[str, JsonValue]:
        """Write the settings back as the mapping they are read from.

        Args:
            settings (List[JsonEntry]): The entries.

        Returns:
            Dict[str, JsonValue]: The values by key, in the order of the entries.
        """
        return {entry.key: entry.value for entry in settings}

    @field_validator("locked", mode="before")
    def validate_locked(cls, value: JsonValue) -> List[str]:
        """Check that the locked paths are dotted paths under shared keys, each once.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: The paths, empty for ``None``.

        Raises:
            SECompanyConfigInvalidLocked: If the value is no list, a path is no string, has an empty segment or
                whitespace, starts with a key that is not shared, or is listed twice.
        """
        if value is None:
            return []
        action = f"Must be a list of dotted key paths, each once, under {', '.join(cls.SHARED_KEYS)}."
        if not isinstance(value, list):
            raise SECompanyConfigInvalidLocked(f"Invalid locked: {value!r}.", action)
        paths: List[str] = []
        for path in value:
            if not isinstance(path, str):
                raise SECompanyConfigInvalidLocked(f"Invalid locked: {path!r}.", action)
            segments = path.split(".")
            clean = all(segment.split() == [segment] for segment in segments)
            if not clean or segments[0] not in cls.SHARED_KEYS or path in paths:
                raise SECompanyConfigInvalidLocked(f"Invalid locked: {path!r}.", action)
            paths.append(path)
        return paths

    @field_validator("overrides", mode="before")
    def validate_overrides(cls, value: JsonValue) -> Optional[str]:
        """Check that ``overrides`` stays inside the project.

        Args:
            value (JsonValue): The raw path.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SECompanyConfigInvalidOverrides: If the value is no string, is empty, absolute or holds ``..``.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text or PurePosixPath(text).is_absolute() or ".." in PurePosixPath(text).parts:
            raise SECompanyConfigInvalidOverrides(
                f"Invalid overrides: {value!r}.", "Must be a relative POSIX path without '..'."
            )
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_locked(self, key: str) -> bool:
        """Tell whether a key path is locked, by itself or by a path above it.

        Args:
            key (str): The dotted key path.

        Returns:
            bool: ``True`` when the key is a locked path or lies below one.
        """
        return any(key == path or key.startswith(f"{path}.") for path in self.locked)
