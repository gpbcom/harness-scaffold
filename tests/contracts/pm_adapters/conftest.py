from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, Iterator, List, Type

# Third-party imports
import pytest
from _pytest.python import Metafunc

# First-party imports
from hscaffold.adapters.pm.project_tool import ProjectToolAdapter
from hscaffold.models.pm_adapters.column_mappings.column_mapping import ColumnMapping
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.registry.registry import Registry
from tests.contracts.pm_adapters.fakes.fake_pm_tool import FakePmToolAdapter
from tests.registry.throw_away_package import ThrowAwayPackage


def pytest_generate_tests(metafunc: Metafunc) -> None:
    if "adapter_class" not in metafunc.fixturenames:
        return
    registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])
    classes: List[Type[ProjectToolAdapter]] = [FakePmToolAdapter]
    classes.extend(registry.get(RegistryKind.PM_TOOL, name) for name in registry.names(RegistryKind.PM_TOOL))
    metafunc.parametrize("adapter_class", classes, ids=[adapter.__name__ for adapter in classes])


@pytest.fixture
def column_mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
    )


@pytest.fixture
def adapter(adapter_class: Type[ProjectToolAdapter], column_mapping: ColumnMapping) -> ProjectToolAdapter:
    return adapter_class(mapping=column_mapping)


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
