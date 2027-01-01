from __future__ import annotations

# Standard library imports
from pathlib import PurePosixPath
from typing import Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.setup.summary.clash.clash import SummaryClash
from hscaffold.model.module.setup.summary.exception import (
    SESetupSummaryInvalidAnswers,
    SESetupSummaryInvalidClashes,
    SESetupSummaryInvalidFolder,
    SESetupSummaryInvalidGroups,
    SESetupSummaryInvalidSkipped,
    SESetupSummaryInvalidWarnings,
)
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup


class SetupSummary(BaseModel):
    """What ``hscaffold init`` will write, shown for confirmation before anything is written.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        folder (str): The project folder.
        answers (List[TextEntry]): The answer line of each top-level key of harness.yaml, in file order, dumped as
            the mapping of key to line.
        groups (List[SummaryFileGroup]): The files, grouped by source.
        clashes (List[SummaryClash]): The files claimed by two sources.
        skipped (List[str]): The choices skipped.
        warnings (List[str]): The warnings to show.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    folder: str = Field(description="The project folder.")
    answers: List[TextEntry] = Field(default=[], description="The answer line of each harness.yaml key.")
    groups: List[SummaryFileGroup] = Field(default_factory=list, description="The files, grouped by source.")
    clashes: List[SummaryClash] = Field(default_factory=list, description="The files claimed by two sources.")
    skipped: List[str] = Field(default_factory=list, description="The choices skipped.")
    warnings: List[str] = Field(default_factory=list, description="The warnings to show.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("folder", mode="before")
    def validate_folder(cls, value: JsonValue) -> JsonValue:
        """Check that ``folder`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped folder.

        Raises:
            SESetupSummaryInvalidFolder: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESetupSummaryInvalidFolder(f"Invalid folder: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("answers", mode="before")
    def validate_answers(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read ``answers`` from a mapping of key to line or from a list of entries, and turn ``None`` into ``[]``.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw input.

        Returns:
            List[TextEntry]: The answers, in their order.

        Raises:
            SESetupSummaryInvalidAnswers: If the value is no mapping or list, holds an empty key or line, or names a
                key twice.
        """
        if value is None:
            return []
        refusal = SESetupSummaryInvalidAnswers(
            f"Invalid answers: {value!r}.",  # noqa: E501
            "Must map each key once to a non-empty line.",
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": line} for key, line in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        if any(not entry.key.strip() or not entry.value.strip() for entry in entries):
            raise refusal
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_serializer("answers")
    def serialize_answers(self, answers: List[TextEntry]) -> Dict[str, str]:
        """Write ``answers`` back as the mapping of key to line.

        Args:
            answers (List[TextEntry]): The answers of the summary.

        Returns:
            Dict[str, str]: The line of each key, in the list's order.
        """
        return {entry.key: entry.value for entry in answers}

    @field_validator("groups", mode="before")
    def validate_groups(cls, value: JsonValue) -> JsonValue:
        """Check that ``groups`` is a list and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The groups.

        Raises:
            SESetupSummaryInvalidGroups: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SESetupSummaryInvalidGroups(f"Invalid groups: {value!r}.", "Must be a list.")
        return list(value)

    @field_validator("clashes", mode="before")
    def validate_clashes(cls, value: JsonValue) -> JsonValue:
        """Check that ``clashes`` is a list and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The clashes.

        Raises:
            SESetupSummaryInvalidClashes: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SESetupSummaryInvalidClashes(f"Invalid clashes: {value!r}.", "Must be a list.")
        return list(value)

    @field_validator("skipped", mode="before")
    def validate_skipped(cls, value: JsonValue) -> JsonValue:
        """Check that every item of ``skipped`` is a non-empty string, strip it and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped items.

        Raises:
            SESetupSummaryInvalidSkipped: If the value is no list or holds an empty item.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SESetupSummaryInvalidSkipped(f"Invalid skipped: {value!r}.", "Must be a list.")
        items: List[JsonValue] = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise SESetupSummaryInvalidSkipped(f"Invalid skipped item: {item!r}.", "Must be a non-empty string.")
            items.append(item.strip())
        return items

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> JsonValue:
        """Check that every item of ``warnings`` is a non-empty string, strip it and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped items.

        Raises:
            SESetupSummaryInvalidWarnings: If the value is no list or holds an empty item.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SESetupSummaryInvalidWarnings(f"Invalid warnings: {value!r}.", "Must be a list.")
        items: List[JsonValue] = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise SESetupSummaryInvalidWarnings(f"Invalid warning: {item!r}.", "Must be a non-empty string.")
            items.append(item.strip())
        return items

    @property
    def file_count(self) -> int:
        """Count the files of every group.

        Returns:
            int: The sum of the paths of the groups.
        """
        return sum(len(group.paths) for group in self.groups)

    @property
    def folders(self) -> List[str]:
        """List the folders the files go in.

        Returns:
            List[str]: The sorted distinct parents of the paths, ``.`` for a file at the root.
        """
        return sorted({str(PurePosixPath(path).parent) for group in self.groups for path in group.paths})

    @property
    def is_clashing(self) -> bool:
        """Tell whether two sources claim the same file.

        Returns:
            bool: True when there is a clash.
        """
        return bool(self.clashes)
