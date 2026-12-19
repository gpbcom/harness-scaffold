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
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.language.pack.fake.pack import FakeLanguagePack
from tests.contract.language.pack.fake.stand_in_project_pack import StandInProjectPack
from tests.extension.registry.throw_away_package import ThrowAwayPackage


def pytest_generate_tests(metafunc: Metafunc) -> None:
    if "pack_class" not in metafunc.fixturenames:
        return
    registry = Registry(contracts=[LanguagePack.CONTRACT])
    classes: List[Type[LanguagePack]] = [FakeLanguagePack]
    classes.extend(
        registry.get(RegistryKind.LANGUAGE_PACK, name) for name in registry.names(RegistryKind.LANGUAGE_PACK)
    )
    classes = [StandInProjectPack if pack.TAKES_COMMANDS else pack for pack in classes]
    ids = ["GenericPack" if pack is StandInProjectPack else pack.__name__ for pack in classes]
    metafunc.parametrize("pack_class", classes, ids=ids)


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
def project_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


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
