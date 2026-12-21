from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.git.pipeline.image.exception import (
    SEPipelineImageInvalidContext,
    SEPipelineImageInvalidFile,
    SEPipelineImageInvalidName,
)
from hscaffold.model.core.config.harness_section import HarnessSection


class PipelineImage(HarnessSection):
    """One container image a project builds, in ``git.pipeline.images`` of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        name (str): The image repository, such as ``registry.example.com/acme/api``.
        file (str): The Dockerfile, as a relative POSIX path.
        context (str): The build context, as a relative POSIX folder.
    """

    SECTION: ClassVar[str] = "git.pipeline.images"

    name: str = Field(description="The image repository, such as registry.example.com/acme/api.")
    file: str = Field(default="Dockerfile", description="The Dockerfile, as a relative POSIX path.")
    context: str = Field(default=".", description="The build context, as a relative POSIX folder.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check the image name.

        Args:
            value (JsonValue): The raw image name.

        Returns:
            str: The stripped name.

        Raises:
            SEPipelineImageInvalidName: If it is not a string, is empty or holds whitespace.
        """
        if isinstance(value, str) and value.strip() and not any(c.isspace() for c in value.strip()):
            return value.strip()
        raise SEPipelineImageInvalidName(
            f"Invalid git.pipeline.images.name: {value!r}.",
            "Give an image repository with no space, such as registry.example.com/acme/api.",
        )

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check the Dockerfile path.

        Args:
            value (JsonValue): The raw path, or None.

        Returns:
            str: The stripped path, or the default.

        Raises:
            SEPipelineImageInvalidFile: If it is not a relative POSIX path.
        """
        if value is None:
            return "Dockerfile"
        if isinstance(value, str) and PipelineImage.is_relative_path(value.strip()):
            return value.strip()
        raise SEPipelineImageInvalidFile(
            f"Invalid git.pipeline.images.file: {value!r}.",
            "Give a relative path with no .. segment, such as Dockerfile.",
        )

    @field_validator("context", mode="before")
    def validate_context(cls, value: JsonValue) -> str:
        """Check the build context.

        Args:
            value (JsonValue): The raw folder, or None.

        Returns:
            str: The stripped folder, or the default.

        Raises:
            SEPipelineImageInvalidContext: If it is not a relative POSIX folder.
        """
        if value is None:
            return "."
        if isinstance(value, str) and PipelineImage.is_relative_path(value.strip()):
            return value.strip()
        raise SEPipelineImageInvalidContext(
            f"Invalid git.pipeline.images.context: {value!r}.",
            "Give a relative folder with no .. segment, such as . or services/api.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def is_relative_path(path: str) -> bool:
        """Tell whether a stripped string is a relative POSIX path.

        Args:
            path (str): The stripped string.

        Returns:
            bool: ``True`` when it is not empty, not absolute and has no ``..`` segment.
        """
        return bool(path) and not path.startswith("/") and ".." not in path.split("/")
