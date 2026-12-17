from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.exception import SERegistryContractError, SERegistryUnknownNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.git.host.fake.host import FakeGitHost
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestAdapterLookupGitHost:
    FAKE_TARGET: ClassVar[str] = "tests.contract.git.host.fake.host:FakeGitHost"

    def _plain_config(self) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "plain"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def test_the_adapter_class_of_the_configured_host_is_found_through_the_registry(
        self, install_package: Callable[[str], ThrowAwayPackage], registry: Registry
    ) -> None:
        install_package("plain-host").declare(RegistryKind.GIT_HOST.group, "plain", self.FAKE_TARGET).install()

        found = AdapterLookup(registry).git_host_class(self._plain_config())

        assert found is FakeGitHost

    def test_the_adapter_is_built_with_the_git_section_and_an_agent_by_default(
        self, install_package: Callable[[str], ThrowAwayPackage], registry: Registry
    ) -> None:
        install_package("plain-host").declare(RegistryKind.GIT_HOST.group, "plain", self.FAKE_TARGET).install()
        config = self._plain_config()

        built = AdapterLookup(registry).git_host(config)

        assert isinstance(built, FakeGitHost)
        assert built.config == config.git
        assert built.caller is GitCaller.AGENT

    def test_the_adapter_is_built_for_a_person_when_asked(
        self, install_package: Callable[[str], ThrowAwayPackage], registry: Registry
    ) -> None:
        install_package("plain-host").declare(RegistryKind.GIT_HOST.group, "plain", self.FAKE_TARGET).install()

        built = AdapterLookup(registry).git_host(self._plain_config(), GitCaller.PERSON)

        assert built.caller is GitCaller.PERSON

    def test_a_host_with_no_adapter_installed_is_refused(self, registry: Registry) -> None:
        with pytest.raises(SERegistryUnknownNameError):
            AdapterLookup(registry).git_host_class(self._plain_config())

    def test_an_adapter_missing_an_operation_is_refused_by_the_registry(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], registry: Registry
    ) -> None:
        module = f"{site.name}_incomplete"
        source = (
            "from tests.contract.git.host.fake.incomplete_git_host import IncompleteGitHost\n"
            'Host = IncompleteGitHost().without("describe")\n'
        )
        package = install_package("incomplete-host").module(module, source)
        package.declare(RegistryKind.GIT_HOST.group, "plain", f"{module}:Host").install()

        with pytest.raises(SERegistryContractError):
            AdapterLookup(registry).git_host_class(self._plain_config())

    def test_a_class_with_every_operation_that_is_no_adapter_subclass_is_refused_naming_the_host(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], registry: Registry
    ) -> None:
        module = f"{site.name}_not_a_subclass"
        source = (
            "from hscaffold.extension.adapter.git.host import GitHostAdapter\n"
            "body = {name: (lambda self, *args, **kwargs: None) for name in GitHostAdapter.OPERATIONS}\n"
            'body["INTERFACE_VERSION"] = "1"\n'
            'Host = type("NotAnAdapter", (), body)\n'
        )
        package = install_package("not-an-adapter").module(module, source)
        package.declare(RegistryKind.GIT_HOST.group, "plain", f"{module}:Host").install()

        with pytest.raises(SERegistryContractError) as caught:
            AdapterLookup(registry).git_host_class(self._plain_config())

        assert "plain" in str(caught.value)

    def test_the_lookup_source_names_no_host(self) -> None:
        source = (
            Path(__file__).resolve().parents[4] / "src" / "hscaffold" / "extension" / "adapter" / "lookup" / "lookup.py"
        )
        text = source.read_text(encoding="utf-8").lower()

        for host in ("github", "gitlab", "bitbucket", "plain"):
            assert host not in text
