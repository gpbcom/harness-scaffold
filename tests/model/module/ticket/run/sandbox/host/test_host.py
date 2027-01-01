from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.module.ticket.run.sandbox.host.exception import (
    SEInvalidSandboxGitHostsException,
    SESandboxGitHostsInvalidHosts,
)
from hscaffold.model.module.ticket.run.sandbox.host.host import SandboxGitHosts


def valid_data() -> Dict[str, JsonValue]:
    return {
        "github": ["api.github.com", "github.com"],
        "gitlab": ["gitlab.com"],
        "bitbucket": ["bitbucket.org"],
        "plain": [],
    }


def empty_data() -> Dict[str, List[str]]:
    return {host.value: [] for host in GitHost}


class TestSandboxGitHosts:
    def test_defaults(self) -> None:
        assert SandboxGitHosts().model_dump(mode="json", by_alias=True) == empty_data()

    def test_full_valid_construction(self) -> None:
        data = valid_data()
        data["github"] = [" API.GitHub.com ", "github.com"]

        git_hosts = SandboxGitHosts.model_validate(data)

        assert git_hosts.model_dump(mode="json", by_alias=True) == valid_data()

    def test_none_becomes_the_default(self) -> None:
        git_hosts = SandboxGitHosts.model_validate({host.value: None for host in GitHost})

        assert git_hosts == SandboxGitHosts()

    @pytest.mark.parametrize("host", [host.value for host in GitHost])
    @pytest.mark.parametrize(
        "hosts",
        ["github.com", 1, {"github.com": "github.com"}, [""], ["   "], [1], ["github.com", None]],
    )
    def test_rejects_bad_values(self, host: str, hosts: JsonValue) -> None:
        with pytest.raises(SESandboxGitHostsInvalidHosts) as error:
            SandboxGitHosts.model_validate({host: hosts})

        assert isinstance(error.value, SEInvalidSandboxGitHostsException)
        assert isinstance(error.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["no-such-host"] = ["github.com"]

        with pytest.raises(ValidationError):
            SandboxGitHosts.model_validate(data)

    def test_round_trip(self) -> None:
        git_hosts = SandboxGitHosts.model_validate(valid_data())
        dumped = git_hosts.model_dump(mode="json", by_alias=True)

        assert dumped == valid_data()
        assert SandboxGitHosts.model_validate(dumped) == git_hosts

    @pytest.mark.parametrize("host", list(GitHost))
    def test_names_gives_a_copy_of_the_hosts_of_one_git_host(self, host: GitHost) -> None:
        git_hosts = SandboxGitHosts.model_validate(valid_data())

        names = git_hosts.names(host)
        assert names == valid_data()[host.value]
        names.append("changed.example")

        assert git_hosts.names(host) == valid_data()[host.value]
