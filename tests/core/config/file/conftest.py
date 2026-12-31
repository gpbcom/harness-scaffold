from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.core.config.company.conftest import CompanyProject


@pytest.fixture
def company_project(tmp_path: Path) -> CompanyProject:
    return CompanyProject(tmp_path)
