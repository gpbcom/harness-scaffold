from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.module.ticket.run.sandbox.exception import (
    SEInvalidSandboxHostCatalogException,
    SESandboxHostCatalogInvalidGitHosts,
)
from hscaffold.model.module.ticket.run.sandbox.host.host import SandboxGitHosts
from hscaffold.model.module.ticket.run.sandbox.sandbox import SandboxHostCatalog


def valid_data() -> Dict[str, JsonValue]:
    return {"git-hosts": {"github": ["api.github.com", "github.com"], "plain": []}}


class TestSandboxHostCatalog:
    def test_defaults(self) -> None:
        assert SandboxHostCatalog.model_validate({}).git_hosts == SandboxGitHosts()

    def test_full_valid_construction(self) -> None:
        catalog = SandboxHostCatalog.model_validate(
            {"git-hosts": {"github": [" API.GitHub.com ", "github.com"], "plain": []}}
        )

        assert catalog.git_hosts == SandboxGitHosts(github=["api.github.com", "github.com"])

    def test_a_sandbox_git_hosts_is_taken(self) -> None:
        git_hosts = SandboxGitHosts(gitlab=["gitlab.com"])

        catalog = SandboxHostCatalog.model_validate({"git-hosts": git_hosts})

        assert catalog.git_hosts == git_hosts

    def test_none_becomes_the_default(self) -> None:
        assert SandboxHostCatalog.model_validate({"git-hosts": None}).git_hosts == SandboxGitHosts()

    @pytest.mark.parametrize(
        "git_hosts",
        [
            "github.com",
            ["github.com"],
            1,
            {"no-such-host": ["github.com"]},
            {"github": "github.com"},
            {"github": None},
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

    @pytest.mark.parametrize(
        "git_hosts",
        [
            "quoted-value",
            ["quoted-value"],
            {"quoted-value": ["github.com"]},
            {"github": "quoted-value"},
            {"github": ["quoted-value", ""]},
        ],
    )
    def test_a_refused_value_is_never_quoted_in_the_message(self, git_hosts: JsonValue) -> None:
        with pytest.raises(SESandboxHostCatalogInvalidGitHosts) as error:
            SandboxHostCatalog.model_validate({"git-hosts": git_hosts})

        assert "quoted-value" not in str(error.value)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["unknown"] = True

        with pytest.raises(ValidationError):
            SandboxHostCatalog.model_validate(data)

    def test_round_trip(self) -> None:
        catalog = SandboxHostCatalog.model_validate(valid_data())
        dumped = catalog.model_dump(mode="json", by_alias=True)

        assert SandboxHostCatalog.model_validate(dumped) == catalog

    def test_the_sandbox_section_of_app_yaml_is_given_back_as_read(self) -> None:
        section = AppConfigFile().section("sandbox")

        catalog = SandboxHostCatalog.model_validate(section)

        assert catalog.model_dump(mode="json", by_alias=True) == section

    @pytest.mark.parametrize(
        ("host", "hosts"),
        [("github", ["api.github.com", "github.com"]), ("gitlab", []), ("bitbucket", []), ("plain", [])],
        ids=["present", "absent-gitlab", "absent-bitbucket", "empty"],
    )
    def test_hosts_of_gives_the_hosts_of_one_git_host(self, host: str, hosts: List[str]) -> None:
        catalog = SandboxHostCatalog.model_validate(valid_data())

        assert catalog.hosts_of(GitHost(host)) == hosts
