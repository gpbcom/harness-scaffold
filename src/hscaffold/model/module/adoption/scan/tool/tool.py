from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.module.adoption.scan.file.exception import SEInvalidFileFindingException
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.tool.exception import (
    SEToolFindingInvalidFiles,
    SEToolFindingInvalidId,
    SEToolFindingInvalidName,
)


class ToolFinding(BaseModel):
    """One AI tool the scan found, with the files that show it.

    Attributes:
        id (str): The tool's id.
        name (str): The tool's display name.
        files (List[FileFinding]): The files that show the tool, at least one.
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

    id: str = Field(description="The tool's id.")
    name: str = Field(description="The tool's display name.")
    files: List[FileFinding] = Field(description="The files that show the tool, at least one.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEToolFindingInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolFindingInvalidId("Invalid id.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEToolFindingInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolFindingInvalidName("Invalid name.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[FileFinding]:
        """Check that ``files`` is a non-empty list of file findings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[FileFinding]: The findings.

        Raises:
            SEToolFindingInvalidFiles: If the value is not a non-empty list of valid file findings.
        """
        if not isinstance(value, list) or not value:
            raise SEToolFindingInvalidFiles("Invalid files.", "Must be a list of at least one file finding.")
        findings: List[FileFinding] = []
        for item in value:
            try:
                findings.append(item if isinstance(item, FileFinding) else FileFinding.model_validate(item))
            except (SEInvalidFileFindingException, ValidationError) as error:
                raise SEToolFindingInvalidFiles("Invalid files.", "Every file must be a valid file finding.") from error
        return findings
