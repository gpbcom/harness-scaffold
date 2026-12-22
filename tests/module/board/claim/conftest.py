from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.module.board.claim.stand_in_tool import StandInTool


@pytest.fixture
def stand_in_tool() -> StandInTool:
    return StandInTool()
