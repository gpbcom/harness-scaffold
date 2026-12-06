from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.managed.overrides.override_folder import OverrideFolder


@pytest.fixture
def scope_root(tmp_path: Path) -> Path:
    return tmp_path


@pytest.fixture
def override_folder(scope_root: Path) -> OverrideFolder:
    return OverrideFolder(scope_root)
