from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.adapter.git.pipeline.file.exception import (
    SEPipelineFileInvalidKind,
    SEPipelineFileInvalidPath,
    SEPipelineFileInvalidTemplate,
)


class PipelineFile(BaseModel):
    """A CI or issue-form file of a Git host, as a managed file.

    Attributes:
        path (str): The relative path of the file, with ``/`` separators on every system.
        template (str): The template the file is rendered from.
        kind (ManagedFileKind): The kind of managed file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The relative path of the file, with / separators on every system.")
    template: str = Field(description="The template the file is rendered from.")
    kind: ManagedFileKind = Field(default=ManagedFileKind.CI, description="The kind of managed file.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that the path is a relative POSIX path.

        Args:
            value (JsonValue): The raw path.

        Returns:
            str: The stripped path.

        Raises:
            SEPipelineFileInvalidPath: If the value is not a relative path with ``/`` separators.
        """
        if (
            not isinstance(value, str)
            or not value.strip()
            or value.strip().startswith(("/", "~"))
            or "\\" in value
            or ".." in value.strip().split("/")
            or (len(value.strip()) >= 2 and value.strip()[0].isalpha() and value.strip()[1] == ":")
        ):
            raise SEPipelineFileInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path with / separators, with no .. part and no drive letter.",
            )
        return value.strip()

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that the template is a non-empty string.

        Args:
            value (JsonValue): The raw template.

        Returns:
            str: The stripped template.

        Raises:
            SEPipelineFileInvalidTemplate: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPipelineFileInvalidTemplate(
                f"Invalid template: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ManagedFileKind:
        """Check that the kind is a ``ManagedFileKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            ManagedFileKind: The kind, or ``CI`` for ``None``.

        Raises:
            SEPipelineFileInvalidKind: If the value is not a kind.
        """
        if value is None:
            return ManagedFileKind.CI
        if isinstance(value, ManagedFileKind):
            return value
        if isinstance(value, str) and value in {kind.value for kind in ManagedFileKind}:
            return ManagedFileKind(value)
        raise SEPipelineFileInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in ManagedFileKind)}.",
        )
