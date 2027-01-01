from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.module.board.issue.report.exception import (
    SEIssueFormReportInvalidHost,
    SEIssueFormReportInvalidPaths,
    SEIssueFormReportInvalidSkipped,
)


class IssueFormReport(BaseModel):
    """What rendering the issue forms of a Git host gave.

    Attributes:
        host (str): The identifier of the Git host adapter.
        paths (List[str]): The relative POSIX paths of the forms rendered, sorted and unique.
        skipped (List[TextEntry]): Each form path not rendered, as ``key``, with its reason.
        degradation (Optional[Degradation]): What the host could not do, if anything.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    host: str = Field(description="The identifier of the Git host adapter.")
    paths: List[str] = Field(
        default_factory=list, description="The relative POSIX paths of the forms rendered, sorted and unique."
    )
    skipped: List[TextEntry] = Field(default_factory=list, description="Each form path not rendered, with its reason.")
    degradation: Optional[Degradation] = Field(default=None, description="What the host could not do, if anything.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("host", mode="before")
    def validate_host(cls, value: JsonValue) -> str:
        """Check that the host is a non-empty string.

        Args:
            value (JsonValue): The raw host.

        Returns:
            str: The stripped host.

        Raises:
            SEIssueFormReportInvalidHost: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEIssueFormReportInvalidHost(
                f"Invalid host: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("paths", mode="before")
    def validate_paths(cls, value: JsonValue) -> List[str]:
        """Check that the paths are sorted, unique and non-empty strings.

        Args:
            value (JsonValue): The raw paths.

        Returns:
            List[str]: The paths, or an empty list for ``None``.

        Raises:
            SEIssueFormReportInvalidPaths: If the value is not such a list.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEIssueFormReportInvalidPaths(
                f"Invalid paths: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        paths = [str(item) for item in value]
        if paths != sorted(set(paths)):
            raise SEIssueFormReportInvalidPaths(
                f"Invalid paths: {value!r}.",
                "Must be sorted and hold no duplicate.",
            )
        return paths

    @field_validator("skipped", mode="before")
    def validate_skipped(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Check that every skipped path has a reason, both non-empty strings, and that no path is given twice.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw skipped forms, a mapping or a list.

        Returns:
            List[TextEntry]: The skipped forms, in their order, or an empty list for ``None``.

        Raises:
            SEIssueFormReportInvalidSkipped: If the value is no such mapping or list.
        """
        if value is None:
            return []
        refusal = SEIssueFormReportInvalidSkipped(
            f"Invalid skipped: {value!r}.",
            "Must map each form path to its reason, both non-empty strings.",
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        if not all(entry.key.strip() and entry.value.strip() for entry in read):
            raise refusal
        if len({entry.key for entry in read}) != len(read):
            raise refusal
        return read

    @field_serializer("skipped")
    def serialize_skipped(self, skipped: List[TextEntry]) -> Dict[str, str]:
        """Write ``skipped`` back as the mapping of form path to reason.

        Args:
            skipped (List[TextEntry]): The skipped forms.

        Returns:
            Dict[str, str]: The mapping, in the list's order.
        """
        return {entry.key: entry.value for entry in skipped}

    def off(self) -> bool:
        """Tell whether the host is plain Git's Off.

        Returns:
            bool: True when a degradation is set and it is Off.
        """
        return self.degradation is not None and self.degradation.off
