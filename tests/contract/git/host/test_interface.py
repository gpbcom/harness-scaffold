from __future__ import annotations

# Standard library imports
import re
from inspect import iscoroutinefunction
from pathlib import Path
from typing import Callable, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestGitHostInterface:
    ADAPTERS = ("github", "gitlab", "bitbucket", "plain")
    SYNCHRONOUS = (
        "describe",
        "claims_remote",
        "ci_files",
        "ci_actor",
        "reserved_operations",
        "agent_operations",
        "long_lived_branches",
        "check_caller",
        "check_branch",
        "degrade",
        "issue_form_files",
        "pipeline_files",
    )
    SOURCE = Path(__file__).resolve().parents[4] / "src" / "hscaffold"

    def _adapter(self, name: str) -> Type[GitHostAdapter]:
        return Registry(contracts=[GitHostAdapter.CONTRACT]).get(RegistryKind.GIT_HOST, name)

    @pytest.mark.parametrize("name", ADAPTERS)
    def test_every_registered_adapter_speaks_interface_version_two(self, name: str, git_config: GitConfig) -> None:
        adapter_class = self._adapter(name)

        assert adapter_class.INTERFACE_VERSION == "2"
        assert adapter_class(git_config, GitCaller.PERSON).describe().interface_version == "2"

    @pytest.mark.parametrize("name", ADAPTERS)
    def test_every_operation_that_calls_the_host_or_git_is_a_coroutine_function(self, name: str) -> None:
        adapter_class = self._adapter(name)
        operations = [*GitHostAdapter.OPERATIONS, "release_assets", "secret_exists"]

        blocking = [
            operation
            for operation in operations
            if operation not in self.SYNCHRONOUS and not iscoroutinefunction(getattr(adapter_class, operation))
        ]

        assert blocking == []

    @pytest.mark.parametrize("name", ADAPTERS)
    def test_the_operations_that_only_read_or_build_stay_synchronous(self, name: str) -> None:
        adapter_class = self._adapter(name)

        coroutines = [method for method in self.SYNCHRONOUS if iscoroutinefunction(getattr(adapter_class, method))]

        assert coroutines == []

    def test_a_git_host_that_declares_interface_version_one_is_refused_naming_version_two(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        module = f"{site.name}_version_one"
        source = (
            "from tests.contract.git.host.fake.host import FakeGitHost\n\n\n"
            "class Host(FakeGitHost):\n"
            '    INTERFACE_VERSION = "1"\n'
        )
        package = install_package("version-one-host").module(module, source)
        package.declare(RegistryKind.GIT_HOST.group, "version-one", f"{module}:Host").install()
        registry = Registry(contracts=[GitHostAdapter.CONTRACT], paths=[str(site)])

        with pytest.raises(SERegistryContractError) as caught:
            registry.get(RegistryKind.GIT_HOST, "version-one")

        assert "needs interface version '1'" in str(caught.value)
        assert "The engine speaks interface versions 2." in str(caught.value)

    def test_no_adapter_nor_http_client_nor_approval_repository_runs_an_event_loop_or_a_thread_of_its_own(
        self,
    ) -> None:
        files: List[Path] = [
            *sorted((self.SOURCE / "extension" / "adapter" / "git").rglob("*.py")),
            self.SOURCE / "extension" / "adapter" / "http" / "git.py",
            self.SOURCE / "module" / "lifecycle" / "approval" / "repository" / "repository.py",
        ]
        forbidden = re.compile(r"asyncio\.run|to_thread|ThreadPoolExecutor|threading")

        found = [
            f"{path.relative_to(self.SOURCE)}: {word}"
            for path in files
            for word in sorted(set(forbidden.findall(path.read_text(encoding="utf-8"))))
        ]

        assert found == []

    def test_no_module_sends_an_operation_of_the_git_host_to_a_thread(self) -> None:
        files = sorted((self.SOURCE / "module").rglob("*.py"))
        operations = "|".join(GitHostAdapter.OPERATIONS)
        threaded = re.compile(rf"\bto_thread\(\s*(?:\w+\.)+({operations})\s*[,)]")

        found = [
            f"{path.relative_to(self.SOURCE)}: {operation}"
            for path in files
            for operation in threaded.findall(path.read_text(encoding="utf-8"))
        ]

        assert files
        assert found == []
