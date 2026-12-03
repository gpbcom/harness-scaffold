from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.harness.checks.load.helpers import HELD_ENV, SLOTS_ENV


@pytest.fixture(autouse=True)
def no_slot_held(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run each test as a process that holds no heavy-work slot, even when ``checks.py`` or the hook runs the suite."""
    monkeypatch.delenv(HELD_ENV, raising=False)
    monkeypatch.delenv(SLOTS_ENV, raising=False)
