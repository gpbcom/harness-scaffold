from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.module.ticket.run.sandbox.exception import SESandboxHostCatalogInvalidGitHosts
from hscaffold.model.module.ticket.run.sandbox.host.exception import SESandboxGitHostsInvalidHosts
from hscaffold.model.module.ticket.run.sandbox.host.host import SandboxGitHosts


class SandboxHostCatalog(BaseModel):
    """The ``sandbox`` section: the network hosts of each Git host.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case keys.
        git_hosts (SandboxGitHosts): The network hosts of each Git host, in lower case.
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

    git_hosts: SandboxGitHosts = Field(
        default_factory=SandboxGitHosts, description="The network hosts of each Git host."
    )

    @field_validator("git_hosts", mode="before")
    def validate_git_hosts(cls, value: JsonValue) -> SandboxGitHosts:
        """Check the hosts of each Git host.

        Args:
            value (JsonValue): The raw mapping, a ``SandboxGitHosts``, or ``None``.

        Returns:
            SandboxGitHosts: The hosts of each Git host, empty for ``None``.

        Raises:
            SESandboxHostCatalogInvalidGitHosts: If the value is not a mapping of Git hosts to lists of host names.
        """
        if value is None:
            return SandboxGitHosts()
        if isinstance(value, SandboxGitHosts):
            return value
        invalid = SESandboxHostCatalogInvalidGitHosts(
            "Invalid git_hosts.",  # noqa: E501
            "Must be a mapping from each Git host to a list of non-empty host names.",
        )
        known: List[str] = [host.value for host in GitHost]
        if not isinstance(value, dict) or not all(
            key in known and isinstance(names, list) for key, names in value.items()
        ):
            raise invalid
        try:
            return SandboxGitHosts.model_validate(value)
        except SESandboxGitHostsInvalidHosts as error:
            raise invalid from error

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
        return self.git_hosts.names(host)
