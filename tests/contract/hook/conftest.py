from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest
from _pytest.python import Metafunc

# First-party imports
from tests.contract.hook.contract import HookContract


def pytest_generate_tests(metafunc: Metafunc) -> None:
    if "mapping" not in metafunc.fixturenames:
        return
    found = HookContract().discover()
    metafunc.parametrize("mapping", list(found.values()), ids=list(found))


@pytest.fixture
def contract() -> HookContract:
    return HookContract()


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    working = tmp_path / "project"
    working.mkdir()
    monkeypatch.chdir(working)
    return working
