from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.verdict.enums import CheckStatus


class TestEnums:
    def test_the_check_statuses_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "FAILED": "failed",
            "PASSED": "passed",
            "SKIPPED": "skipped",
            "TIMED_OUT": "timed-out",
        }

        assert {status.name: status.value for status in CheckStatus} == expected

    def test_a_check_status_is_built_from_its_value(self) -> None:
        assert CheckStatus("timed-out") is CheckStatus.TIMED_OUT

    def test_an_unknown_check_status_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid CheckStatus"):
            CheckStatus("timed_out")
