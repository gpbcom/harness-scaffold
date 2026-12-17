from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus


class TestEnums:
    def test_the_done_statuses_have_their_values(self) -> None:
        expected: Dict[str, str] = {"FAILED": "failed", "NOT_APPLICABLE": "not-applicable", "PASSED": "passed"}

        assert {status.name: status.value for status in DoneStatus} == expected

    def test_a_done_status_is_built_from_its_value(self) -> None:
        assert DoneStatus("not-applicable") is DoneStatus.NOT_APPLICABLE

    def test_an_unknown_done_status_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid DoneStatus"):
            DoneStatus("not_applicable")
