from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Type

# Third-party imports
import pytest
from _pytest.python import Metafunc
from pydantic import JsonValue

# First-party imports
from hscaffold.adapters.git.git_host import GitHostAdapter
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.registry.registry import Registry
from tests.contracts.git_hosts.fakes.fake_git_host import FakeGitHost
from tests.contracts.git_hosts.fakes.limited_git_host import LimitedGitHost
from tests.registry.throw_away_package import ThrowAwayPackage


def pytest_generate_tests(metafunc: Metafunc) -> None:
    if "adapter_class" not in metafunc.fixturenames:
        return
    registry = Registry(contracts=[GitHostAdapter.CONTRACT])
    classes: List[Type[GitHostAdapter]] = [FakeGitHost, LimitedGitHost]
    classes.extend(registry.get(RegistryKind.GIT_HOST, name) for name in registry.names(RegistryKind.GIT_HOST))
    metafunc.parametrize("adapter_class", classes, ids=[adapter.__name__ for adapter in classes])


@pytest.fixture
def harness_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["fake"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


@pytest.fixture
def git_config(harness_config: HarnessConfig) -> GitConfig:
    return harness_config.git


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    monkeypatch.syspath_prepend(str(tmp_path))
    yield tmp_path
    root = str(tmp_path.resolve())
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if file and str(Path(file).resolve()).startswith(root):
            del sys.modules[name]


@pytest.fixture
def install_package(site: Path) -> Callable[[str], ThrowAwayPackage]:
    def build(package: str) -> ThrowAwayPackage:
        return ThrowAwayPackage(site, package)

    return build
