from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from tests.engine.orchestrator.fix.router.stand_in_review import StandInReview


class TestOnlyOwn:
    def test_entries_naming_own_files_only_are_own(self) -> None:
        router = FixRouter(StandInReview().tasks())
        assert router.only_own("K01", ["src/pkg/a.py:3", "`tests/pkg/test_a.py`"]) is True

    @pytest.mark.parametrize(
        "blocked_by",
        [
            ["src/pkg/a.py", "pyproject.toml"],
            ["src/pkg/a.py", "no file named here"],
            ["no file named here"],
            [],
        ],
    )
    def test_anything_else_is_not_own(self, blocked_by: List[str]) -> None:
        router = FixRouter(StandInReview().tasks())
        assert router.only_own("K01", blocked_by) is False
