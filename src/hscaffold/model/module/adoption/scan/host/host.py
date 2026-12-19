from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.scan.host.exception import (
    SEHostFindingInvalidAdapterId,
    SEHostFindingInvalidAdapterName,
    SEHostFindingInvalidAddress,
    SEHostFindingInvalidRemote,
)


class HostFinding(BaseModel):
    """The Git host the scan found, or plain Git with no remote.

    Attributes:
        adapter_id (Optional[str]): The registered id of the adapter that claims the remote.
        adapter_name (Optional[str]): The adapter's display name.
        remote (Optional[str]): The name of the Git remote.
        address (Optional[str]): The remote as ``<host>/<path>``, with no scheme, no ``@`` and no port.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    adapter_id: Optional[str] = Field(
        default=None, description="The registered id of the adapter that claims the remote."
    )
    adapter_name: Optional[str] = Field(default=None, description="The adapter's display name.")
    remote: Optional[str] = Field(default=None, description="The name of the Git remote.")
    address: Optional[str] = Field(default=None, description="The remote as <host>/<path>, with no scheme, @ or port.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("adapter_id", mode="before")
    def validate_adapter_id(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``adapter_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped id.

        Raises:
            SEHostFindingInvalidAdapterId: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHostFindingInvalidAdapterId("Invalid adapter-id.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("adapter_name", mode="before")
    def validate_adapter_name(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``adapter_name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name.

        Raises:
            SEHostFindingInvalidAdapterName: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHostFindingInvalidAdapterName("Invalid adapter-name.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("remote", mode="before")
    def validate_remote(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``remote`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped remote.

        Raises:
            SEHostFindingInvalidRemote: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHostFindingInvalidRemote("Invalid remote.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``address`` is ``<host>/<path>``, never quoting it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped address.

        Raises:
            SEHostFindingInvalidAddress: If the value is not a string of the form ``<host>/<path>``, holds a
                scheme, an ``@`` or a port.
        """
        if value is None:
            return None
        message = "Must be <host>/<path>, with no scheme, no @ and no port."
        if not isinstance(value, str) or not value.strip():
            raise SEHostFindingInvalidAddress("Invalid address.", message)
        text = value.strip()
        if "://" in text or "@" in text or ":" in text.split("/", 1)[0]:
            raise SEHostFindingInvalidAddress("Invalid address.", message)
        return text
