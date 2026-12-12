from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.managed.overrides.merges.merge import OverrideMerge


@pytest.fixture
def merge() -> OverrideMerge:
    return OverrideMerge()
