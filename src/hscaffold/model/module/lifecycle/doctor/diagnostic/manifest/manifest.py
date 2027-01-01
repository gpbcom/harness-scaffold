from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
)

# First-party imports
from hscaffold.model.module.lifecycle.doctor.diagnostic.manifest.exception import SEDiagnosticManifestsInvalidPath


class DiagnosticManifests(BaseModel):
    """The manifest path a doctor run shows for each scope, written as a mapping (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the aliases, by Python
            name too.
        project (Optional[str]): The manifest of the project scope, if there is one.
        global_ (Optional[str]): The manifest of the global scope, if there is one, written ``global``.
    """

    model_config = ConfigDict(
        extra="forbid", frozen=True, validate_by_name=True, validate_by_alias=True, serialize_by_alias=True
    )

    project: Optional[str] = Field(default=None, description="The manifest of the project scope.")
    global_: Optional[str] = Field(default=None, alias="global", description="The manifest of the global scope.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> Optional[str]:
        """Check that ``project`` is ``None`` or a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEDiagnosticManifestsInvalidPath: If the value is no string or is empty.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEDiagnosticManifestsInvalidPath(
            f"Invalid project: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("global_", mode="before")
    def validate_global_(cls, value: JsonValue) -> Optional[str]:
        """Check that ``global`` is ``None`` or a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEDiagnosticManifestsInvalidPath: If the value is no string or is empty.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEDiagnosticManifestsInvalidPath(
            f"Invalid global: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @model_serializer(mode="wrap")
    def serialize_manifests(self, handler: SerializerFunctionWrapHandler) -> Dict[str, str]:
        """Write only the scopes that have a manifest.

        Args:
            handler (Callable): Pydantic's own serialiser.

        Returns:
            Dict[str, str]: The path of each scope that is set.
        """
        return {scope: path for scope, path in handler(self).items() if path is not None}
