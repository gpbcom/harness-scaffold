from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.index.entry.entry import PackIndexEntry
from hscaffold.model.extension.registry.source.index.exception import (
    SEPackIndexDuplicateName,
    SEPackIndexInvalidPacks,
)


class PackIndex(BaseModel):
    """The content of a pack index file, which the engine reads and never writes (REQ-T01-11).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the index file in its repository.
        packs (List[PackIndexEntry]): The entries, in the order of the file, each name once.
    """

    FILE_NAME: ClassVar[str] = "hscaffold-index.yaml"

    model_config = ConfigDict(extra="forbid", frozen=True)

    packs: List[PackIndexEntry] = Field(default_factory=list, description="The packs the index lists.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("packs", mode="before")
    def validate_packs(cls, value: Union[JsonValue, List[PackIndexEntry]]) -> List[PackIndexEntry]:
        """Check that ``packs`` is a list of entries whose names are all different.

        Args:
            value (Union[JsonValue, List[PackIndexEntry]]): The raw input.

        Returns:
            List[PackIndexEntry]: The entries, in the order given.

        Raises:
            SEPackIndexInvalidPacks: If the value is no list, or holds an item that is no mapping or entry.
            SEPackIndexDuplicateName: If two entries share a name.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, PackIndexEntry)) for item in value):
            raise SEPackIndexInvalidPacks("Invalid packs: not a list of entries.", "Must be a list of mappings.")
        entries = [PackIndexEntry.model_validate(item) for item in value]
        names = [entry.name for entry in entries]
        repeated = sorted({name for name in names if names.count(name) > 1})
        if repeated:
            raise SEPackIndexDuplicateName(
                f"Invalid packs: the name {repeated[0]!r} is listed twice.", "Must list each name once."
            )
        return entries

    def find(self, name: str) -> Optional[PackIndexEntry]:
        """Find the entry of one name.

        Args:
            name (str): The name looked for, compared as it is.

        Returns:
            Optional[PackIndexEntry]: The entry, or ``None`` when the index lists no such name.
        """
        return next((entry for entry in self.packs if entry.name == name), None)
