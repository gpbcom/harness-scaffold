from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.language_packs.relative_paths.relative_path import RelativePath
from hscaffold.models.language_packs.skeleton_files.exceptions import (
    SESkeletonFileInvalidKind,
    SESkeletonFileInvalidTargetPath,
    SESkeletonFileInvalidTemplate,
)
from hscaffold.models.managed.enums import ManagedFileKind


class SkeletonFile(BaseModel):
    """One file a language pack's skeleton creates, rendered from a template of the pack.

    Attributes:
        target_path (str): The relative POSIX path of the file to create.
        template (str): The name of the template in the pack's ``templates/`` folder.
        kind (ManagedFileKind): The kind of managed file, ``skeleton`` by default.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    target_path: str = Field(description="The relative POSIX path of the file to create.")
    template: str = Field(description="The name of the template in the pack's templates folder.")
    kind: ManagedFileKind = Field(default=ManagedFileKind.SKELETON, description="The kind of managed file.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("target_path", mode="before")
    def validate_target_path(cls, value: JsonValue) -> str:
        """Check that ``target_path`` is a relative POSIX path other than the root and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESkeletonFileInvalidTargetPath: If the value is no string or no relative file path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SESkeletonFileInvalidTargetPath(
                f"Invalid target_path: {value!r}.", "Must be a relative POSIX path of one file."
            )
        return value.strip()

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that ``template`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped template name.

        Raises:
            SESkeletonFileInvalidTemplate: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESkeletonFileInvalidTemplate(f"Invalid template: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ManagedFileKind:
        """Check that ``kind`` is a managed file kind, or its value, and default it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ManagedFileKind: The kind, ``skeleton`` when the value is None.

        Raises:
            SESkeletonFileInvalidKind: If the value is no kind.
        """
        if value is None:
            return ManagedFileKind.SKELETON
        if isinstance(value, ManagedFileKind):
            return value
        try:
            if isinstance(value, str):
                return ManagedFileKind(value.strip())
        except ValueError as error:
            raise SESkeletonFileInvalidKind(f"Invalid kind: {value!r}.", "Must be a managed file kind.") from error
        raise SESkeletonFileInvalidKind(f"Invalid kind: {value!r}.", "Must be a managed file kind.")
