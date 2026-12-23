from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import keyring
import pytest

# First-party imports
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.module.adoption.screen.step.helpers import a_gui, a_harness, a_project, an_adoption, free_port


@pytest.fixture(autouse=True)
def _empty_keyring() -> Iterator[None]:
    previous = keyring.get_keyring()
    keyring.set_keyring(StandInKeyring())
    yield
    keyring.set_keyring(previous)


@pytest.fixture
def port() -> int:
    return free_port()


@pytest.fixture
def child_port() -> int:
    return free_port()


@pytest.fixture
def shop(tmp_path: Path, port: int, child_port: int) -> Path:
    a_project(tmp_path, child_port)
    a_harness(tmp_path, a_gui(an_adoption(port, child_port)))
    return tmp_path
