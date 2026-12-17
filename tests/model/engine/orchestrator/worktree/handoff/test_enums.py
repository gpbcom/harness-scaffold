from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus


class TestEnums:
    def test_the_handoff_statuses_have_their_values(self) -> None:
        assert HandoffStatus.BLOCKED.value == "blocked"
        assert HandoffStatus.DONE.value == "done"
        assert HandoffStatus.FAILED.value == "failed"

    def test_the_handoff_status_has_exactly_its_pinned_members(self) -> None:
        assert [status.name for status in HandoffStatus] == ["BLOCKED", "DONE", "FAILED"]

    @pytest.mark.parametrize("value", ["blocked", "done", "failed"])
    def test_a_member_is_built_from_its_value(self, value: str) -> None:
        assert HandoffStatus(value).value == value
        assert HandoffStatus(value) == value

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="skipped"):
            HandoffStatus("skipped")
