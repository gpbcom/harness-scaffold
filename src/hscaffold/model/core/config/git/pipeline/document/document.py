from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.git.pipeline.document.exception import (
    SEApiDocumentInvalidExportCommand,
    SEApiDocumentInvalidPath,
    SEApiDocumentInvalidSeedVariable,
)
from hscaffold.model.core.config.git.pipeline.image.image import PipelineImage
from hscaffold.model.core.config.harness_section import HarnessSection


class ApiDocument(HarnessSection):
    """One committed API document, in ``git.pipeline.api-documents`` of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        SEED_PATTERN (ClassVar[str]): The pattern of an environment variable name.
        path (str): The relative POSIX path of the committed openapi.json.
        export_command (str): The command that writes the document again.
        seed_variable (str): The environment variable that fixes the hash seed of the export.
    """

    SECTION: ClassVar[str] = "git.pipeline.api-documents"
    SEED_PATTERN: ClassVar[str] = r"^[A-Z_][A-Z0-9_]*$"

    path: str = Field(description="The relative POSIX path of the committed openapi.json.")
    export_command: str = Field(description="The command that writes the document again.")
    seed_variable: str = Field(
        default="PYTHONHASHSEED", description="The environment variable that fixes the hash seed of the export."
    )

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check the document path.

        Args:
            value (JsonValue): The raw path.

        Returns:
            str: The stripped path.

        Raises:
            SEApiDocumentInvalidPath: If it is not a relative POSIX path.
        """
        if isinstance(value, str) and PipelineImage.is_relative_path(value.strip()):
            return value.strip()
        raise SEApiDocumentInvalidPath(
            f"Invalid git.pipeline.api-documents.path: {value!r}.",
            "Give a relative path with no .. segment, such as docs/openapi.json.",
        )

    @field_validator("export_command", mode="before")
    def validate_export_command(cls, value: JsonValue) -> str:
        """Check the export command.

        Args:
            value (JsonValue): The raw command.

        Returns:
            str: The stripped command.

        Raises:
            SEApiDocumentInvalidExportCommand: If it is not a string or is empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEApiDocumentInvalidExportCommand(
            f"Invalid git.pipeline.api-documents.export-command: {value!r}.",
            "Give the command that writes the document, such as make openapi.",
        )

    @field_validator("seed_variable", mode="before")
    def validate_seed_variable(cls, value: JsonValue) -> str:
        """Check the seed variable.

        Args:
            value (JsonValue): The raw variable name, or None.

        Returns:
            str: The variable name, or the default.

        Raises:
            SEApiDocumentInvalidSeedVariable: If it is not an upper-case variable name.
        """
        if value is None:
            return "PYTHONHASHSEED"
        if isinstance(value, str) and re.match(ApiDocument.SEED_PATTERN, value):
            return value
        raise SEApiDocumentInvalidSeedVariable(
            f"Invalid git.pipeline.api-documents.seed-variable: {value!r}.",
            "Give an upper-case environment variable name, such as PYTHONHASHSEED.",
        )
