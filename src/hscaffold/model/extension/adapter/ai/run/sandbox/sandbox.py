from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.sandbox.exception import (
    SESandboxPolicyInvalidHosts,
    SESandboxPolicyInvalidRequired,
)


class SandboxPolicy(BaseModel):
    """The sandbox a writing agent run asks for.

    Attributes:
        hosts (List[str]): The network hosts the run may reach, lower-cased, sorted and each once.
        required (bool): Whether a writing run is refused when the sandbox cannot run.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hosts: List[str] = Field(default_factory=list, description="The network hosts the run may reach.")
    required: bool = Field(default=False, description="Whether a writing run is refused when the sandbox cannot run.")

    @field_validator("hosts", mode="before")
    def validate_hosts(cls, value: JsonValue) -> List[str]:
        """Check that the hosts are a list of host names, and normalise them.

        Args:
            value (JsonValue): The raw hosts.

        Returns:
            List[str]: The stripped and lower-cased hosts, sorted and each once.

        Raises:
            SESandboxPolicyInvalidHosts: If the value is not a list of host names.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SESandboxPolicyInvalidHosts(
                f"Invalid hosts: {value!r}.",
                "Must be a list of host names, such as [pypi.org].",
            )
        hosts: List[str] = []
        for item in value:
            host = item.strip().lower() if isinstance(item, str) else ""
            if not host or "/" in host or any(character.isspace() for character in host):
                raise SESandboxPolicyInvalidHosts(
                    f"Invalid hosts: {value!r}.",
                    "Must be a list of host names, such as [pypi.org].",
                )
            hosts.append(host)
        return sorted(set(hosts))

    @field_validator("required", mode="before")
    def validate_required(cls, value: JsonValue) -> bool:
        """Check that ``required`` is a bool or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            bool: The value, False for None.

        Raises:
            SESandboxPolicyInvalidRequired: If the value is neither None nor a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SESandboxPolicyInvalidRequired(
                f"Invalid required: {value!r}.",
                "Must be true or false.",
            )
        return value
