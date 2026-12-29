from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.extension.pack.release.artefact.exception import (
    SEReleaseArtefactInvalidBuild,
    SEReleaseArtefactInvalidCredentialKey,
    SEReleaseArtefactInvalidFiles,
    SEReleaseArtefactInvalidKind,
    SEReleaseArtefactInvalidName,
    SEReleaseArtefactInvalidPublish,
    SEReleaseArtefactInvalidPublishTo,
    SEReleaseArtefactInvalidWorkingFolder,
)


class ReleaseArtefact(BaseModel):
    """An artefact of a release, which a language pack builds and may publish.

    Attributes:
        NAME_PATTERN (str): The pattern a name matches in full.
        name (str): The artefact's name.
        kind (ArtefactKind): The kind of artefact, always a package.
        build (List[str]): The build program and its arguments.
        working_folder (str): The relative folder the commands run in.
        files (List[str]): The patterns of the files the build makes, relative to the working folder.
        publish (List[str]): The publish program and its arguments, empty when the artefact is not published.
        publish_to (Optional[str]): The index or registry the artefact is published to.
        credential_key (Optional[str]): The name of the host's secret the publication uses.
    """

    NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The artefact's name.")
    kind: ArtefactKind = Field(default=ArtefactKind.PACKAGE, description="The kind of artefact, always a package.")
    build: List[str] = Field(description="The build program and its arguments.")
    working_folder: str = Field(default=".", description="The relative folder the commands run in.")
    files: List[str] = Field(description="The patterns of the files the build makes.")
    publish: List[str] = Field(default=[], description="The publish program and its arguments.")
    publish_to: Optional[str] = Field(default=None, description="The index or registry published to.")
    credential_key: Optional[str] = Field(default=None, description="The name of the secret the publication uses.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name matches ``NAME_PATTERN``.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseArtefactInvalidName: If the value is not a string that matches the pattern.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.NAME_PATTERN, value.strip()):
            raise SEReleaseArtefactInvalidName(
                f"Invalid name: {value!r}.",
                f"Must match {cls.NAME_PATTERN}.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ArtefactKind:
        """Check that the kind is a package.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            ArtefactKind: The package kind, also when the value is None.

        Raises:
            SEReleaseArtefactInvalidKind: If the value is any other kind, or no kind.
        """
        if value is None or value == ArtefactKind.PACKAGE:
            return ArtefactKind.PACKAGE
        raise SEReleaseArtefactInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be {ArtefactKind.PACKAGE.value}.",
        )

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> List[str]:
        """Check that the build command is a non-empty list of non-empty strings.

        Args:
            value (JsonValue): The raw command.

        Returns:
            List[str]: The stripped command.

        Raises:
            SEReleaseArtefactInvalidBuild: If the value is not such a list.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SEReleaseArtefactInvalidBuild(
                f"Invalid build: {value!r}.",
                "Must be a non-empty list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("working_folder", mode="before")
    def validate_working_folder(cls, value: JsonValue) -> str:
        """Check that the working folder is a relative POSIX path.

        Args:
            value (JsonValue): The raw working folder.

        Returns:
            str: The stripped working folder, ``.`` if None.

        Raises:
            SEReleaseArtefactInvalidWorkingFolder: If the value is not a relative path.
        """
        if value is None:
            return "."
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=True):
            raise SEReleaseArtefactInvalidWorkingFolder(
                f"Invalid working_folder: {value!r}.",
                "Must be a relative POSIX path inside the project.",
            )
        return value.strip()

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that the files are a non-empty list of relative POSIX patterns.

        Args:
            value (JsonValue): The raw patterns.

        Returns:
            List[str]: The stripped patterns.

        Raises:
            SEReleaseArtefactInvalidFiles: If the value is not such a list.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and RelativePath().is_relative(item, allow_root=False) for item in value)
        ):
            raise SEReleaseArtefactInvalidFiles(
                f"Invalid files: {value!r}.",
                "Must be a non-empty list of relative POSIX patterns.",
            )
        return [str(item).strip() for item in value]

    @field_validator("publish", mode="before")
    def validate_publish(cls, value: JsonValue) -> List[str]:
        """Check that the publish command is a list of non-empty strings.

        Args:
            value (JsonValue): The raw command.

        Returns:
            List[str]: The stripped command, empty if None.

        Raises:
            SEReleaseArtefactInvalidPublish: If the value is not such a list.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEReleaseArtefactInvalidPublish(
                f"Invalid publish: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("publish_to", mode="before")
    def validate_publish_to(cls, value: JsonValue) -> Optional[str]:
        """Check that the publication's target is absent or a non-empty string.

        Args:
            value (JsonValue): The raw target.

        Returns:
            Optional[str]: The stripped target, or None.

        Raises:
            SEReleaseArtefactInvalidPublishTo: If the value is neither None nor a non-empty string.

        Notes:
            - **The value is not quoted**, since a URL may hold credentials.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReleaseArtefactInvalidPublishTo(
                f"Invalid publish_to: a {type(value).__name__}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("credential_key", mode="before")
    def validate_credential_key(cls, value: JsonValue) -> Optional[str]:
        """Check that the credential key is absent or a non-empty string.

        Args:
            value (JsonValue): The raw key.

        Returns:
            Optional[str]: The stripped key, or None.

        Raises:
            SEReleaseArtefactInvalidCredentialKey: If the value is neither None nor a non-empty string.

        Notes:
            - **The value is not quoted**, since it may be a secret given by mistake.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReleaseArtefactInvalidCredentialKey(
                f"Invalid credential_key: a {type(value).__name__}.",
                "Must be a non-empty string.",
            )
        return value.strip()
