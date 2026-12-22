from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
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
        skipped (Dict[str, str]): Each form path not rendered, with its reason.
        degradation (Optional[Degradation]): What the host could not do, if anything.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    host: str = Field(description="The identifier of the Git host adapter.")
    paths: List[str] = Field(
        default_factory=list, description="The relative POSIX paths of the forms rendered, sorted and unique."
    )
    skipped: Dict[str, str] = Field(default_factory=dict, description="Each form path not rendered, with its reason.")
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
    def validate_skipped(cls, value: JsonValue) -> Dict[str, str]:
        """Check that every skipped path has a reason, both non-empty strings.

        Args:
            value (JsonValue): The raw skipped forms.

        Returns:
            Dict[str, str]: The skipped forms, or an empty dictionary for ``None``.

        Raises:
            SEIssueFormReportInvalidSkipped: If the value is not such a dictionary.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(
            isinstance(path, str) and path.strip() and isinstance(reason, str) and reason.strip()
            for path, reason in value.items()
        ):
            raise SEIssueFormReportInvalidSkipped(
                f"Invalid skipped: {value!r}.",
                "Must map each form path to its reason, both non-empty strings.",
            )
        return {str(path): str(reason) for path, reason in value.items()}

    def off(self) -> bool:
        """Tell whether the host is plain Git's Off.

        Returns:
            bool: True when a degradation is set and it is Off.
        """
        return self.degradation is not None and self.degradation.off
