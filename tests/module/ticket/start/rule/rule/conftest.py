from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_repository, write_plan


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A Git repository on develop, without a language, holding an approved plan of the ticket."""
    a_repository(tmp_path)
    write_plan(tmp_path, TICKET, ["src/own.py"])
    return tmp_path


@pytest.fixture
def python_root(tmp_path: Path) -> Path:
    """A Git repository on develop with the Python pack, holding an approved plan of the ticket."""
    a_repository(tmp_path, ["python"])
    write_plan(tmp_path, TICKET, ["pyproject.toml", "README.md"])
    return tmp_path
