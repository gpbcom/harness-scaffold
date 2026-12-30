from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.entry.exception import (
    SEManifestEntryInvalidHash,
    SEManifestEntryInvalidKeys,
    SEManifestEntryInvalidOwner,
    SEManifestEntryInvalidTeamEntry,
)
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey


class ManifestEntry(ManagedFile):
    """One entry of a manifest: a managed file with the hash of its content.

    Attributes:
        HASH_PATTERN (ClassVar[str]): The pattern a hash fully matches, ``sha256:`` and 64 lower-case hex digits.
        TEAM_TOOL (ClassVar[str]): The ``tool`` of a team-owned entry.
        TEAM_TEMPLATE (ClassVar[str]): The ``template`` of a team-owned entry.
        hash (str): The hash of the file's content.
        owner (ManifestOwner): Who owns the file, the engine unless the entry says otherwise.
        keys (Optional[List[ManagedKey]]): The keys the harness manages in a key-managed file, possibly none, or
            ``None`` for a file managed whole.

    Notes:
        - A file is key-managed exactly when ``keys`` is not ``None``: an empty list still says so.
        - A ``None`` ``keys`` is left out of the manifest, so a manifest without it keeps its bytes (D47).
    """

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    TEAM_TOOL: ClassVar[str] = "team"
    TEAM_TEMPLATE: ClassVar[str] = "none"

    hash: str = Field(description="The hash of the file's content, sha256: and 64 lower-case hex digits.")
    owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description="Who owns the file, engine or team.")
    keys: Optional[List[ManagedKey]] = Field(
        default=None,
        description="The keys the harness manages in a key-managed file, None when the file is managed whole.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> str:
        """Check that ``hash`` is a well-formed sha256 hash and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped hash.

        Raises:
            SEManifestEntryInvalidHash: If the value is no string or does not fully match the pattern.
        """
        text = value.strip() if isinstance(value, str) else None
        if text is None or re.fullmatch(cls.HASH_PATTERN, text) is None:
            raise SEManifestEntryInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> ManifestOwner:
        """Check that ``owner`` is a manifest owner or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ManifestOwner: The owner, the engine when the value is ``None``.

        Raises:
            SEManifestEntryInvalidOwner: If the value is no owner.
        """
        if value is None:
            return ManifestOwner.ENGINE
        if isinstance(value, ManifestOwner):
            return value
        allowed = [owner.value for owner in ManifestOwner]
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is not None and text in allowed:
            return ManifestOwner(text)
        raise SEManifestEntryInvalidOwner(f"Invalid owner: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("keys", mode="before")
    def validate_keys(
        cls, value: Union[JsonValue, List[ManagedKey]]
    ) -> Optional[List[Union[ManagedKey, Dict[str, JsonValue]]]]:
        """Check that ``keys`` is a list of managed keys or their mappings.

        Args:
            value (Union[JsonValue, List[ManagedKey]]): The raw input.

        Returns:
            Optional[List[Union[ManagedKey, Dict[str, JsonValue]]]]: The items, or ``None`` when the value is
                ``None``.

        Raises:
            SEManifestEntryInvalidKeys: If the value is no list, or an item is neither a key nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, list):
            items = [item for item in value if isinstance(item, (ManagedKey, dict))]
            if len(items) == len(value):
                return items
        raise SEManifestEntryInvalidKeys(f"Invalid keys: {value!r}.", "Must be a list of keys, each with its hash.")

    @model_validator(mode="after")
    def validate_team_entry(self) -> ManifestEntry:  # noqa: N804
        """Check that a team-owned entry names nothing of the engine's.

        Returns:
            ManifestEntry: The entry, unchanged.

        Raises:
            SEManifestEntryInvalidTeamEntry: If a team-owned entry has another tool or template, or an override.
        """
        if self.is_team_owned and (
            self.tool != self.TEAM_TOOL or self.template != self.TEAM_TEMPLATE or self.override is not None
        ):
            raise SEManifestEntryInvalidTeamEntry(
                f"Invalid team-owned entry: {self.path!r}.",
                f"Must have tool {self.TEAM_TOOL!r}, template {self.TEAM_TEMPLATE!r} and no override.",
            )
        return self

    @property
    def is_team_owned(self) -> bool:
        """Tell whether the team owns the file.

        Returns:
            bool: ``True`` when ``owner`` is ``team``.
        """
        return self.owner is ManifestOwner.TEAM
