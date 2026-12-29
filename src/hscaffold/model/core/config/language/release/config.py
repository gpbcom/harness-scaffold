from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.release.exception import (
    SELanguageReleaseConfigInvalidFiles,
    SELanguageReleaseConfigInvalidPublish,
)


class LanguageReleaseConfig(HarnessSection):
    """The ``release`` key of a ``languages`` entry of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``languages.release``.
        VERSION_PLACEHOLDER (ClassVar[str]): The text of the version command that stands for the version.
        version (Optional[LanguageCommandConfig]): The command that writes a release's version, or ``None``.
        build (Optional[LanguageCommandConfig]): The command that builds the package, or ``None``.
        files (List[str]): The patterns of the files the build makes, relative to the build's working folder.
        publish (Optional[LanguageCommandConfig]): The command that publishes the files, or ``None``.

    Notes:
        - ``build`` and ``files`` are set together, and ``publish`` needs ``build``.
    """

    SECTION: ClassVar[str] = "languages.release"
    VERSION_PLACEHOLDER: ClassVar[str] = "{version}"

    version: Optional[LanguageCommandConfig] = Field(
        default=None, description="The command that writes a release's version."
    )
    build: Optional[LanguageCommandConfig] = Field(default=None, description="The command that builds the package.")
    files: List[str] = Field(default=[], description="The patterns of the files the build makes.")
    publish: Optional[LanguageCommandConfig] = Field(default=None, description="The command that publishes the files.")

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> JsonValue:
        """Keep the raw version command for its own model to check.

        Args:
            value (JsonValue): The raw version command.

        Returns:
            JsonValue: The value, unchanged.
        """
        return value

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> JsonValue:
        """Keep the raw build command for its own model to check.

        Args:
            value (JsonValue): The raw build command.

        Returns:
            JsonValue: The value, unchanged.
        """
        return value

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> JsonValue:
        """Check that the files are relative POSIX patterns.

        Args:
            value (JsonValue): The raw patterns.

        Returns:
            JsonValue: An empty list for ``None``, else the stripped patterns.

        Raises:
            SELanguageReleaseConfigInvalidFiles: If the value is not a list, or a pattern is not a string, is empty,
                holds a backslash or a ``..`` part, starts with ``/`` or ``~``, or has a drive letter.
        """
        if value is None:
            return []
        action = "Give a list of relative patterns with forward slashes, inside the build's working folder."
        if not isinstance(value, list):
            raise SELanguageReleaseConfigInvalidFiles(f"Invalid languages.release.files: {value!r}.", action)
        patterns: List[JsonValue] = []
        for item in value:
            pattern = item.strip() if isinstance(item, str) else ""
            has_drive = len(pattern) > 1 and pattern[0].isalpha() and pattern[1] == ":"
            if not pattern or "\\" in pattern or ".." in pattern.split("/") or pattern[0] in "/~" or has_drive:
                raise SELanguageReleaseConfigInvalidFiles(f"Invalid languages.release.files: {item!r}.", action)
            patterns.append(pattern)
        return patterns

    @field_validator("publish", mode="before")
    def validate_publish(cls, value: JsonValue) -> JsonValue:
        """Keep the raw publish command for its own model to check.

        Args:
            value (JsonValue): The raw publish command.

        Returns:
            JsonValue: The value, unchanged.
        """
        return value

    @model_validator(mode="after")
    def validate_together(self) -> LanguageReleaseConfig:  # noqa: N804
        """Check the keys that need one another.

        Returns:
            LanguageReleaseConfig: The model, unchanged.

        Raises:
            SELanguageReleaseConfigInvalidFiles: If only one of ``build`` and ``files`` is set.
            SELanguageReleaseConfigInvalidPublish: If ``publish`` is set without ``build``.
        """
        if (self.build is None) == bool(self.files):
            raise SELanguageReleaseConfigInvalidFiles(
                "Invalid languages.release.files: build and files are not set together.",
                "Give both build and files, or neither.",
            )
        if self.publish is not None and self.build is None:
            raise SELanguageReleaseConfigInvalidPublish(
                "Invalid languages.release.publish: there is no build.",
                "Give build and files, or leave publish out.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def version_arguments(self, version: str) -> List[str]:
        """Split the version command into its arguments, with the version in place of each placeholder.

        Args:
            version (str): The release's version.

        Returns:
            List[str]: The arguments, or an empty list without a version command.
        """
        if self.version is None:
            return []
        return [argument.replace(self.VERSION_PLACEHOLDER, version) for argument in self.version.arguments]
