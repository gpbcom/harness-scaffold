from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import signing_world
from tests.module.lifecycle.override.propose.fake.host import StandInHost
from tests.module.lifecycle.override.propose.helpers import a_home


@pytest.fixture(autouse=True)
def local_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
    """Give every test a Git identity of its own and a builder of signed local repositories."""
    return signing_world(tmp_path, monkeypatch)


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = a_home(tmp_path)
    monkeypatch.setenv("HOME", str(folder))
    return folder


@pytest.fixture
def built() -> List[StandInHost]:
    return []
