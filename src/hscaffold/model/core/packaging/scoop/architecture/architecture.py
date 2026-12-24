from __future__ import annotations

# Standard library imports
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.scoop.architecture.exception import SEScoopArchitectureInvalidX64
from hscaffold.model.core.packaging.scoop.installer.installer import ScoopInstaller


class ScoopArchitecture(BaseModel):
    """The installers of a Scoop manifest, by architecture.

    Attributes:
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        x64 (ScoopInstaller): Installer of the 64-bit (x86-64) archive, read and written as ``64bit``.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    x64: ScoopInstaller = Field(alias="64bit", description="The installer of the 64-bit archive.")

    @field_validator("x64", mode="before")
    def validate_x64(cls, value: Union[JsonValue, ScoopInstaller]) -> ScoopInstaller:
        """Check that the value is an installer.

        Args:
            value (Union[JsonValue, ScoopInstaller]): The raw installer.

        Returns:
            ScoopInstaller: The installer.

        Raises:
            SEScoopArchitectureInvalidX64: If the value is not an installer.
        """
        if isinstance(value, ScoopInstaller):
            return value
        if isinstance(value, dict):
            return ScoopInstaller.model_validate(value)
        raise SEScoopArchitectureInvalidX64(
            f"Invalid x64: {value!r}.",
            "Must be an installer or its keys and values.",
        )
