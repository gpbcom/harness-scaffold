from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation


class TestEnums:
    @pytest.mark.parametrize(
        ("name", "value"),
        [
            ("BOARD_SHOW", "board-show"),
            ("DOCTOR", "doctor"),
            ("PROGRESS_REPORT", "progress-report"),
            ("PULL_REQUEST_WATCH", "pull-request-watch"),
            ("TICKET_STATUS", "ticket-status"),
        ],
    )
    def test_each_mcp_operation_has_its_kebab_case_value(self, name: str, value: str) -> None:
        assert McpOperation[name].value == value
        assert McpOperation(value) is McpOperation[name]

    def test_the_mcp_operation_has_the_five_read_operations_only(self) -> None:
        assert [member.name for member in McpOperation] == [
            "BOARD_SHOW",
            "DOCTOR",
            "PROGRESS_REPORT",
            "PULL_REQUEST_WATCH",
            "TICKET_STATUS",
        ]

    def test_an_alias_of_a_member_is_refused_by_unique(self) -> None:
        assert len(McpOperation.__members__) == len(list(McpOperation))

    @pytest.mark.parametrize("value", ["ticket-approve", "push", "board-move", "ticket_status"])
    def test_an_operation_that_writes_is_not_a_member(self, value: str) -> None:
        with pytest.raises(ValueError, match=value):
            McpOperation(value)
