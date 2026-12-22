from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.ledger.exception import (
    SEGenerationLedgerDuplicateEntry,
    SEGenerationLedgerInvalidEntries,
    SEGenerationLedgerInvalidRecord,
)


class GenerationLedger(BaseModel):
    """The pages generated from one interview record.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        record (str): The posix path of the record, relative to the project root.
        entries (List[GenerationEntry]): The pages generated so far.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    record: str = Field(description="The posix path of the record, relative to the project root.")
    entries: List[GenerationEntry] = Field(default=[], description="The pages generated so far.")

    @field_validator("record", mode="before")
    def validate_record(cls, value: JsonValue) -> str:
        """Check that ``record`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEGenerationLedgerInvalidRecord: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEGenerationLedgerInvalidRecord(f"Invalid record: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> JsonValue:
        """Check that ``entries`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEGenerationLedgerInvalidEntries: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGenerationLedgerInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of entries.")
        return value

    @model_validator(mode="after")
    def validate_unique_entries(self) -> GenerationLedger:  # noqa: N804
        """Check that no two entries share one ``item_id`` or one ``spec_id``.

        Returns:
            GenerationLedger: The ledger, unchanged.

        Raises:
            SEGenerationLedgerDuplicateEntry: If two entries share an ``item_id`` or a ``spec_id``.
        """
        item_ids = set()
        spec_ids = set()
        for item in self.entries:
            if item.item_id in item_ids or item.spec_id in spec_ids:
                raise SEGenerationLedgerDuplicateEntry(
                    f"Invalid entries[]: {item.item_id!r} or {item.spec_id!r} is listed twice.",
                    "Must list each item and each page once.",
                )
            item_ids.add(item.item_id)
            spec_ids.add(item.spec_id)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def entry(self, item_id: str) -> Optional[GenerationEntry]:
        """Find the entry of one item.

        Args:
            item_id (str): The item id to look for.

        Returns:
            Optional[GenerationEntry]: The entry whose ``item_id`` equals ``item_id`` exactly, or ``None``.
        """
        for item in self.entries:
            if item.item_id == item_id:
                return item
        return None
