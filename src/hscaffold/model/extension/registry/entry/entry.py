from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.entry.exception import (
    SERegistryEntryInvalidInterfaceVersion,
    SERegistryEntryInvalidKind,
    SERegistryEntryInvalidName,
    SERegistryEntryInvalidPackage,
    SERegistryEntryInvalidPackageVersion,
    SERegistryEntryInvalidTarget,
)
from hscaffold.model.extension.registry.enums import RegistryKind


class RegistryEntry(BaseModel):
    """One installed entry point of one kind, with the interface version its class speaks once described.

    Attributes:
        TARGET_SEPARATOR (ClassVar[str]): The character that splits the module from the attribute in ``target``.
        kind (RegistryKind): The kind of the entry point.
        name (str): The entry point's name, the id used in ``harness.yaml``.
        target (str): The entry point's value, ``module.path:ClassName``.
        package (str): The name of the distribution that declares it.
        package_version (str): That distribution's version.
        interface_version (Optional[str]): The version the class declares, ``None`` until the entry is described.
    """

    TARGET_SEPARATOR: ClassVar[str] = ":"

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: RegistryKind = Field(description="The kind of the entry point.")
    name: str = Field(description="The entry point's name, the id used in harness.yaml.")
    target: str = Field(description="The entry point's value, module.path:ClassName.")
    package: str = Field(description="The name of the distribution that declares the entry point.")
    package_version: str = Field(description="The version of the distribution that declares the entry point.")
    interface_version: Optional[str] = Field(
        default=None, description="The interface version the class declares, None until the entry is described."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _stripped(self, value: JsonValue) -> Optional[str]:
        """Strip a string and refuse anything else.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or is empty once stripped.
        """
        if not isinstance(value, str):
            return None
        return value.strip() or None

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> RegistryKind:
        """Check that ``kind`` is a registry kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RegistryKind: The kind.

        Raises:
            SERegistryEntryInvalidKind: If the value is no kind.
        """
        if isinstance(value, RegistryKind):
            return value
        allowed = [kind.value for kind in RegistryKind]
        if isinstance(value, str) and value in allowed:
            return RegistryKind(value)
        raise SERegistryEntryInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SERegistryEntryInvalidName: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SERegistryEntryInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> str:
        """Check that ``target`` is ``module:attribute`` and strip its parts.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The target, without space around its parts.

        Raises:
            SERegistryEntryInvalidTarget: If the value is not one module and one attribute joined by a colon.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        parts = text.split(cls.TARGET_SEPARATOR) if text is not None else []
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise SERegistryEntryInvalidTarget(
                f"Invalid target: {value!r}.",
                "Must be a module path and an attribute joined by one colon, as in module.path:ClassName.",
            )
        return f"{parts[0].strip()}{cls.TARGET_SEPARATOR}{parts[1].strip()}"

    @field_validator("package", mode="before")
    def validate_package(cls, value: JsonValue) -> str:
        """Check that ``package`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped package name.

        Raises:
            SERegistryEntryInvalidPackage: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SERegistryEntryInvalidPackage(f"Invalid package: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("package_version", mode="before")
    def validate_package_version(cls, value: JsonValue) -> str:
        """Check that ``package_version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SERegistryEntryInvalidPackageVersion: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SERegistryEntryInvalidPackageVersion(
                f"Invalid package_version: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("interface_version", mode="before")
    def validate_interface_version(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``interface_version`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped version.

        Raises:
            SERegistryEntryInvalidInterfaceVersion: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SERegistryEntryInvalidInterfaceVersion(
                f"Invalid interface_version: {value!r}.", "Must be a non-empty string or None."
            )
        return text
