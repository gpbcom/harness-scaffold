from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.module.ticket.start.rule.rule.team.helpers import TwoClones, two_clones


@pytest.fixture
def clones(tmp_path: Path) -> TwoClones:
    """Ana's and Bob's clones of one remote, sharing one board and one Git host."""
    return two_clones(tmp_path)
