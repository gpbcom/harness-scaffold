from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.contract.exception import (
    SERegistryContractInvalidInterfaceVersions,
    SERegistryContractInvalidKind,
    SERegistryContractInvalidOperations,
)
from hscaffold.model.extension.registry.enums import RegistryKind


class RegistryContract(BaseModel):
    """What the engine asks of every implementation of one kind.

    Attributes:
        DEFAULT_INTERFACE_VERSIONS (ClassVar[List[str]]): The interface versions used when none is given.
        kind (RegistryKind): The kind of implementation this contract is about.
        interface_versions (List[str]): The interface versions the engine speaks for that kind, the current one
            then the one before it.
        operations (List[str]): The names of the methods an implementation must have.

    Notes:
        - The default ``["1"]`` of ``interface_versions`` is the Proposed example of I-T01-03, kept until the
          interfaces of the kinds of P1 and P2 exist.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    DEFAULT_INTERFACE_VERSIONS: ClassVar[List[str]] = ["1"]

    kind: RegistryKind = Field(description="The kind of implementation this contract is about.")
    interface_versions: List[str] = Field(
        default_factory=lambda: list(RegistryContract.DEFAULT_INTERFACE_VERSIONS),
        description="The interface versions the engine speaks for that kind, the current one then the one before.",
    )
    operations: List[str] = Field(
        default_factory=list,
        description="The names of the methods an implementation must have.",
    )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> RegistryKind:
        """Check that the kind is a ``RegistryKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            RegistryKind: The kind.

        Raises:
            SERegistryContractInvalidKind: If the value is not a kind.
        """
        if isinstance(value, RegistryKind):
            return value
        if isinstance(value, str) and value in {kind.value for kind in RegistryKind}:
            return RegistryKind(value)
        raise SERegistryContractInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in RegistryKind)}.",
        )

    @field_validator("interface_versions", mode="before")
    def validate_interface_versions(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that the interface versions are a non-empty list of distinct, non-empty strings.

        Args:
            value (Optional[JsonValue]): The raw interface versions.

        Returns:
            List[str]: The stripped interface versions.

        Raises:
            SERegistryContractInvalidInterfaceVersions: If the value is not such a list.
        """
        if value is None:
            return list(cls.DEFAULT_INTERFACE_VERSIONS)
        if not isinstance(value, list) or not value:
            raise SERegistryContractInvalidInterfaceVersions(
                f"Invalid interface_versions: {value!r}.",
                "Must be a non-empty list of strings.",
            )
        versions = [item.strip() if isinstance(item, str) else item for item in value]
        if any(not isinstance(item, str) or not item for item in versions) or len(set(versions)) != len(versions):
            raise SERegistryContractInvalidInterfaceVersions(
                f"Invalid interface_versions: {value!r}.",
                "Must be a list of distinct, non-empty strings.",
            )
        return [str(item) for item in versions]

    @field_validator("operations", mode="before")
    def validate_operations(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that the operations are a list of distinct Python identifiers.

        Args:
            value (Optional[JsonValue]): The raw operations.

        Returns:
            List[str]: The stripped operations.

        Raises:
            SERegistryContractInvalidOperations: If the value is not such a list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERegistryContractInvalidOperations(
                f"Invalid operations: {value!r}.",
                "Must be a list of strings.",
            )
        names = [item.strip() if isinstance(item, str) else item for item in value]
        if any(not isinstance(item, str) or not item.isidentifier() for item in names) or len(set(names)) != len(names):
            raise SERegistryContractInvalidOperations(
                f"Invalid operations: {value!r}.",
                "Must be a list of distinct Python identifiers.",
            )
        return [str(item) for item in names]
