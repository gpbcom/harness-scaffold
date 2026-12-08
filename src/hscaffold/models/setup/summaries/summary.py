from __future__ import annotations

# Standard library imports
from pathlib import PurePosixPath
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.setup.summaries.clashes.summary_clash import SummaryClash
from hscaffold.models.setup.summaries.exceptions import (
    SESetupSummaryInvalidAnswers,
    SESetupSummaryInvalidClashes,
    SESetupSummaryInvalidFolder,
    SESetupSummaryInvalidGroups,
    SESetupSummaryInvalidSkipped,
    SESetupSummaryInvalidWarnings,
)
from hscaffold.models.setup.summaries.file_groups.summary_file_group import SummaryFileGroup


class SetupSummary(BaseModel):
    """What ``hscaffold init`` will write, shown for confirmation before anything is written.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        folder (str): The project folder.
        answers (Dict[str, str]): The answer line of each top-level key of harness.yaml, in file order.
        groups (List[SummaryFileGroup]): The files, grouped by source.
        clashes (List[SummaryClash]): The files claimed by two sources.
        skipped (List[str]): The choices skipped.
        warnings (List[str]): The warnings to show.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    folder: str = Field(description="The project folder.")
    answers: Dict[str, str] = Field(default_factory=dict, description="The answer line of each harness.yaml key.")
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
    def validate_answers(cls, value: JsonValue) -> JsonValue:
        """Check that every key and value of ``answers`` is a non-empty string and turn ``None`` into ``{}``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The answers, in their order.

        Raises:
            SESetupSummaryInvalidAnswers: If the value is no mapping or holds an empty key or value.
        """
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SESetupSummaryInvalidAnswers(f"Invalid answers: {value!r}.", "Must be a mapping.")
        for key, line in value.items():
            if not key.strip() or not isinstance(line, str) or not line.strip():
                raise SESetupSummaryInvalidAnswers(
                    f"Invalid answer: {key!r}: {line!r}.", "Must be a non-empty key and value."
                )
        return value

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
