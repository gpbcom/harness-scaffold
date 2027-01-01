from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.module.ticket.run.sandbox.exception import (
    SEInvalidSandboxHostCatalogException,
    SESandboxHostCatalogInvalidGitHosts,
)
from hscaffold.model.module.ticket.run.sandbox.sandbox import SandboxHostCatalog


def valid_data() -> Dict[str, JsonValue]:
    return {"git-hosts": {"github": ["api.github.com", "github.com"], "plain": []}}


class TestSandboxHostCatalog:
    def test_defaults(self) -> None:
        assert SandboxHostCatalog.model_validate({}).git_hosts == {}

    def test_full_valid_construction(self) -> None:
        catalog = SandboxHostCatalog.model_validate(
            {"git-hosts": {"github": [" API.GitHub.com ", "github.com"], "plain": []}}
        )

        assert catalog.git_hosts == {GitHost("github"): ["api.github.com", "github.com"], GitHost("plain"): []}

    def test_none_becomes_the_default(self) -> None:
        assert SandboxHostCatalog.model_validate({"git-hosts": None}).git_hosts == {}

    @pytest.mark.parametrize(
        "git_hosts",
        [
            "github.com",
            ["github.com"],
            {"no-such-host": ["github.com"]},
            {"github": "github.com"},
            {"github": [""]},
            {"github": ["   "]},
            {"github": [1]},
        ],
    )
    def test_rejects_bad_values(self, git_hosts: JsonValue) -> None:
        expected: Type[SEInvalidModelException] = SESandboxHostCatalogInvalidGitHosts

        with pytest.raises(expected) as error:
            SandboxHostCatalog.model_validate({"git-hosts": git_hosts})
        assert isinstance(error.value, SEInvalidSandboxHostCatalogException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["unknown"] = True

        with pytest.raises(ValidationError):
            SandboxHostCatalog.model_validate(data)

    def test_round_trip(self) -> None:
        catalog = SandboxHostCatalog.model_validate(valid_data())
        dumped = catalog.model_dump(mode="json", by_alias=True)

        assert dumped == valid_data()
        assert SandboxHostCatalog.model_validate(dumped) == catalog

    @pytest.mark.parametrize(
        ("host", "hosts"),
        [("github", ["api.github.com", "github.com"]), ("gitlab", [])],
        ids=["present", "absent"],
    )
    def test_hosts_of_gives_the_hosts_of_one_git_host(self, host: str, hosts: List[str]) -> None:
        catalog = SandboxHostCatalog.model_validate(valid_data())

        assert catalog.hosts_of(GitHost(host)) == hosts
