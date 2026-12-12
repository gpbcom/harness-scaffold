from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.managed.override.merge.merge import OverrideMerge


@pytest.fixture
def merge() -> OverrideMerge:
    return OverrideMerge()
