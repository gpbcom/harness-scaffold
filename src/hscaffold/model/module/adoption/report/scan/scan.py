from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.report.scan.exception import (
    SEReportScanInvalidAiTools,
    SEReportScanInvalidCiFiles,
    SEReportScanInvalidFrontEnds,
    SEReportScanInvalidGitHost,
    SEReportScanInvalidLanguages,
    SEReportScanInvalidPackageManagers,
    SEReportScanInvalidSpecifications,
)


class ReportScan(BaseModel):
    """What the scan of one project found (E-F2-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        languages (List[str]): The languages found.
        package_managers (List[str]): The package managers found.
        git_host (Optional[str]): The Git host, if one is found.
        ci_files (List[str]): The CI files, with ``/``.
        ai_tools (List[str]): The AI coding tools found.
        specifications (List[str]): The paths of the specifications, with ``/``.
        front_ends (List[str]): The paths of the front ends, with ``/``.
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

    languages: List[str] = Field(default=[], description="The languages found.")
    package_managers: List[str] = Field(default=[], description="The package managers found.")
    git_host: Optional[str] = Field(default=None, description="The Git host, if one is found.")
    ci_files: List[str] = Field(default=[], description="The CI files, with /.")
    ai_tools: List[str] = Field(default=[], description="The AI coding tools found.")
    specifications: List[str] = Field(default=[], description="The paths of the specifications, with /.")
    front_ends: List[str] = Field(default=[], description="The paths of the front ends, with /.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> List[str]:
        """Check that ``languages`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped list.

        Raises:
            SEReportScanInvalidLanguages: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEReportScanInvalidLanguages(f"Invalid languages: {value!r}.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @field_validator("package_managers", mode="before")
    def validate_package_managers(cls, value: JsonValue) -> List[str]:
        """Check that ``package_managers`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped list.

        Raises:
            SEReportScanInvalidPackageManagers: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEReportScanInvalidPackageManagers(
                f"Invalid package_managers: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @field_validator("git_host", mode="before")
    def validate_git_host(cls, value: JsonValue) -> Optional[str]:
        """Check that ``git_host`` is absent or a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name, or ``None``.

        Raises:
            SEReportScanInvalidGitHost: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReportScanInvalidGitHost(f"Invalid git_host: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("ci_files", mode="before")
    def validate_ci_files(cls, value: JsonValue) -> List[str]:
        """Check that ``ci_files`` is a list of POSIX paths, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped list.

        Raises:
            SEReportScanInvalidCiFiles: If the value is not a list of non-empty strings without a backslash.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and item.strip() and "\\" not in item for item in value
        ):
            raise SEReportScanInvalidCiFiles(
                f"Invalid ci_files: {value!r}.", "Must be a list of non-empty paths with / separators."
            )
        return [str(item).strip() for item in value]

    @field_validator("ai_tools", mode="before")
    def validate_ai_tools(cls, value: JsonValue) -> List[str]:
        """Check that ``ai_tools`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped list.

        Raises:
            SEReportScanInvalidAiTools: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEReportScanInvalidAiTools(f"Invalid ai_tools: {value!r}.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @field_validator("specifications", mode="before")
    def validate_specifications(cls, value: JsonValue) -> List[str]:
        """Check that ``specifications`` is a list of POSIX paths, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped list.

        Raises:
            SEReportScanInvalidSpecifications: If the value is not a list of non-empty strings without a backslash.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and item.strip() and "\\" not in item for item in value
        ):
            raise SEReportScanInvalidSpecifications(
                f"Invalid specifications: {value!r}.", "Must be a list of non-empty paths with / separators."
            )
        return [str(item).strip() for item in value]

    @field_validator("front_ends", mode="before")
    def validate_front_ends(cls, value: JsonValue) -> List[str]:
        """Check that ``front_ends`` is a list of POSIX paths, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped list.

        Raises:
            SEReportScanInvalidFrontEnds: If the value is not a list of non-empty strings without a backslash.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and item.strip() and "\\" not in item for item in value
        ):
            raise SEReportScanInvalidFrontEnds(
                f"Invalid front_ends: {value!r}.", "Must be a list of non-empty paths with / separators."
            )
        return [str(item).strip() for item in value]
