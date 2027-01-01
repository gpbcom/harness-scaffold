from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.module.ticket.run.sandbox.host.exception import SESandboxGitHostsInvalidHosts


class SandboxGitHosts(BaseModel):
    """The network hosts of each Git host, as the ``git-hosts`` key of the ``sandbox`` section lists them.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads field names and aliases.
        github (List[str]): The network hosts of GitHub, in lower case.
        gitlab (List[str]): The network hosts of GitLab, in lower case.
        bitbucket (List[str]): The network hosts of Bitbucket, in lower case.
        plain (List[str]): The network hosts of a plain Git remote, in lower case.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    github: List[str] = Field(default_factory=list, alias="github", description="The network hosts of GitHub.")
    gitlab: List[str] = Field(default_factory=list, alias="gitlab", description="The network hosts of GitLab.")
    bitbucket: List[str] = Field(default_factory=list, alias="bitbucket", description="The network hosts of Bitbucket.")
    plain: List[str] = Field(
        default_factory=list, alias="plain", description="The network hosts of a plain Git remote."
    )

    @field_validator("github", "gitlab", "bitbucket", "plain", mode="before")
    def validate_hosts(cls, value: JsonValue) -> List[str]:
        """Check the hosts of one Git host, strip them and put them in lower case.

        Args:
            value (JsonValue): The raw list of host names, or ``None``.

        Returns:
            List[str]: The host names, empty for ``None``.

        Raises:
            SESandboxGitHostsInvalidHosts: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        hosts: List[str] = []
        if isinstance(value, list):
            hosts = [name.strip().lower() if isinstance(name, str) else "" for name in value]
        if not isinstance(value, list) or not all(hosts):
            raise SESandboxGitHostsInvalidHosts(
                "Invalid hosts.",  # noqa: E501
                "Must be a list of non-empty host names.",
            )
        return hosts

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self, host: GitHost) -> List[str]:
        """Give the network hosts of one Git host.

        Args:
            host (GitHost): The Git host.

        Returns:
            List[str]: A copy of its hosts, empty when it has none.
        """
        match host:
            case GitHost.GITHUB:
                return list(self.github)
            case GitHost.GITLAB:
                return list(self.gitlab)
            case GitHost.BITBUCKET:
                return list(self.bitbucket)
            case GitHost.PLAIN:
                return list(self.plain)
