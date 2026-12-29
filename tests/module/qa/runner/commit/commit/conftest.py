from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.module.qa.runner.commit.commit.helpers import a_project


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return a_project(tmp_path)
