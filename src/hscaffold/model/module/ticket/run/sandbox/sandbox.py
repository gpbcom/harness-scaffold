from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.module.ticket.run.sandbox.exception import SESandboxHostCatalogInvalidGitHosts


class SandboxHostCatalog(BaseModel):
    """The ``sandbox`` section: the network hosts of each Git host.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case keys.
        git_hosts (Dict[GitHost, List[str]]): The network hosts of each Git host, in lower case.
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

    git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict, description="The network hosts of each Git host.")

    @field_validator("git_hosts", mode="before")
    def validate_git_hosts(cls, value: JsonValue) -> Dict[GitHost, List[str]]:
        """Check the hosts of each Git host, strip them and put them in lower case.

        Args:
            value (JsonValue): The raw mapping, or ``None``.

        Returns:
            Dict[GitHost, List[str]]: The hosts by Git host, empty for ``None``.

        Raises:
            SESandboxHostCatalogInvalidGitHosts: If the value is not a mapping of Git hosts to lists of host names.
        """
        if value is None:
            return {}
        invalid = SESandboxHostCatalogInvalidGitHosts(
            f"Invalid git_hosts: {value!r}.",  # noqa: E501
            "Must be a mapping from each Git host to a list of non-empty host names.",
        )
        if not isinstance(value, dict):
            raise invalid
        known: List[str] = [host.value for host in GitHost]
        git_hosts: Dict[GitHost, List[str]] = {}
        for key, names in value.items():
            if not isinstance(key, str) or key not in known or not isinstance(names, list):
                raise invalid
            hosts: List[str] = [name.strip().lower() if isinstance(name, str) else "" for name in names]
            if not all(hosts):
                raise invalid
            git_hosts[GitHost(key)] = hosts
        return git_hosts

    ############################
    # Publicly Exposed Methods #
    ############################

    def hosts_of(self, host: GitHost) -> List[str]:
        """Give the network hosts of one Git host.

        Args:
            host (GitHost): The Git host.

        Returns:
            List[str]: A copy of its hosts, empty when the catalogue has none.
        """
        return list(self.git_hosts.get(host, []))
