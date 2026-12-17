from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.registry import Registry


@pytest.fixture
def registry(site: Path) -> Registry:
    return Registry(contracts=[GitHostAdapter.CONTRACT], paths=[str(site)])
