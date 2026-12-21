from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.git.pipeline.document.document import ApiDocument
from hscaffold.model.core.config.git.pipeline.exception import (
    SEPipelineConfigInvalidApiDocuments,
    SEPipelineConfigInvalidFrontEnds,
    SEPipelineConfigInvalidImages,
    SEPipelineConfigInvalidPlaywrightCommand,
    SEPipelineConfigInvalidScanCommand,
    SEPipelineConfigInvalidSignCommand,
    SEPipelineConfigInvalidStackFiles,
    SEPipelineConfigNoImage,
    SEPipelineConfigNoPlaywright,
)
from hscaffold.model.core.config.git.pipeline.image.image import PipelineImage
from hscaffold.model.core.config.harness_section import HarnessSection


class PipelineConfig(HarnessSection):
    """The ``git.pipeline`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        images (List[PipelineImage]): The images the project builds.
        sign_command (Optional[str]): The command that signs each image.
        scan_command (Optional[str]): The command that scans each image.
        api_documents (List[ApiDocument]): The committed API documents to check.
        front_ends (List[str]): The front-end folders, as relative POSIX folders.
        stack_files (List[str]): The files that start the stack, as relative POSIX paths.
        playwright_command (Optional[str]): The command that runs the Playwright tests.

    Notes:
        - With the section absent, nothing changes (D47).
    """

    SECTION: ClassVar[str] = "git.pipeline"

    images: List[PipelineImage] = Field(default_factory=list, description="The images the project builds.")
    sign_command: Optional[str] = Field(default=None, description="The command that signs each image.")
    scan_command: Optional[str] = Field(default=None, description="The command that scans each image.")
    api_documents: List[ApiDocument] = Field(default_factory=list, description="The committed API documents to check.")
    front_ends: List[str] = Field(default_factory=list, description="The front-end folders, relative to the root.")
    stack_files: List[str] = Field(default_factory=list, description="The files that start the stack.")
    playwright_command: Optional[str] = Field(default=None, description="The command that runs the Playwright tests.")

    @field_validator("images", mode="before")
    def validate_images(cls, value: JsonValue) -> List[JsonValue]:
        """Check the images.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[JsonValue]: The list, validated item by item afterwards, or an empty one.

        Raises:
            SEPipelineConfigInvalidImages: If it is not a list.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value
        raise SEPipelineConfigInvalidImages(
            f"Invalid git.pipeline.images: {value!r}.",
            "Give a list of images, each with a name.",
        )

    @field_validator("api_documents", mode="before")
    def validate_api_documents(cls, value: JsonValue) -> List[JsonValue]:
        """Check the API documents.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[JsonValue]: The list, validated item by item afterwards, or an empty one.

        Raises:
            SEPipelineConfigInvalidApiDocuments: If it is not a list.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value
        raise SEPipelineConfigInvalidApiDocuments(
            f"Invalid git.pipeline.api-documents: {value!r}.",
            "Give a list of documents, each with a path and an export-command.",
        )

    @field_validator("sign_command", mode="before")
    def validate_sign_command(cls, value: JsonValue) -> Optional[str]:
        """Check the sign command.

        Args:
            value (JsonValue): The raw command, or None.

        Returns:
            Optional[str]: The stripped command, or None.

        Raises:
            SEPipelineConfigInvalidSignCommand: If it is not a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPipelineConfigInvalidSignCommand(
            f"Invalid git.pipeline.sign-command: {value!r}.",
            "Give the command that signs an image, such as cosign sign.",
        )

    @field_validator("scan_command", mode="before")
    def validate_scan_command(cls, value: JsonValue) -> Optional[str]:
        """Check the scan command.

        Args:
            value (JsonValue): The raw command, or None.

        Returns:
            Optional[str]: The stripped command, or None.

        Raises:
            SEPipelineConfigInvalidScanCommand: If it is not a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPipelineConfigInvalidScanCommand(
            f"Invalid git.pipeline.scan-command: {value!r}.",
            "Give the command that scans an image, such as trivy image.",
        )

    @field_validator("playwright_command", mode="before")
    def validate_playwright_command(cls, value: JsonValue) -> Optional[str]:
        """Check the Playwright command.

        Args:
            value (JsonValue): The raw command, or None.

        Returns:
            Optional[str]: The stripped command, or None.

        Raises:
            SEPipelineConfigInvalidPlaywrightCommand: If it is not a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPipelineConfigInvalidPlaywrightCommand(
            f"Invalid git.pipeline.playwright-command: {value!r}.",
            "Give the command that runs the tests, such as pnpm exec playwright test.",
        )

    @field_validator("front_ends", mode="before")
    def validate_front_ends(cls, value: JsonValue) -> List[str]:
        """Check the front-end folders.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[str]: The stripped folders, or an empty list.

        Raises:
            SEPipelineConfigInvalidFrontEnds: If it is not a list of relative POSIX folders.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(
            isinstance(item, str) and PipelineImage.is_relative_path(item.strip()) for item in value
        ):
            return [str(item).strip() for item in value]
        raise SEPipelineConfigInvalidFrontEnds(
            f"Invalid git.pipeline.front-ends: {value!r}.",
            "Give a list of relative folders with no .. segment, such as frontend/app.",
        )

    @field_validator("stack_files", mode="before")
    def validate_stack_files(cls, value: JsonValue) -> List[str]:
        """Check the stack files.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[str]: The stripped paths, or an empty list.

        Raises:
            SEPipelineConfigInvalidStackFiles: If it is not a list of relative POSIX paths.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(
            isinstance(item, str) and PipelineImage.is_relative_path(item.strip()) for item in value
        ):
            return [str(item).strip() for item in value]
        raise SEPipelineConfigInvalidStackFiles(
            f"Invalid git.pipeline.stack-files: {value!r}.",
            "Give a list of relative paths with no .. segment, such as compose.yaml.",
        )

    @model_validator(mode="after")
    def validate_dependencies(self) -> PipelineConfig:  # noqa: N804
        """Check the fields that depend on each other.

        Returns:
            PipelineConfig: The model.

        Raises:
            SEPipelineConfigNoImage: If a sign or scan command is set with no image.
            SEPipelineConfigNoPlaywright: If front ends and the Playwright command do not come together.
        """
        if (self.sign_command or self.scan_command) and not self.images:
            raise SEPipelineConfigNoImage(
                "Invalid git.pipeline.images: none, yet a sign-command or scan-command is set.",
                "Add an image, or remove the sign-command and the scan-command.",
            )
        if bool(self.front_ends) != bool(self.playwright_command):
            raise SEPipelineConfigNoPlaywright(
                "Invalid git.pipeline.playwright-command: it and front-ends come together.",
                "Set both front-ends and playwright-command, or neither.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_empty(self) -> bool:
        """Tell whether the section turns on no safeguard.

        Returns:
            bool: ``True`` when there is no image, no API document and no front end.
        """
        return not (self.images or self.api_documents or self.front_ends)
