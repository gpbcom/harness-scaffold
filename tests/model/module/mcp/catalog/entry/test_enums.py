from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (McpOperation.BOARD_SHOW, "board-show"),
            (McpOperation.DOCTOR, "doctor"),
            (McpOperation.PROGRESS_REPORT, "progress-report"),
            (McpOperation.TICKET_STATUS, "ticket-status"),
        ],
    )
    def test_each_mcp_operation_has_its_kebab_case_value(self, member: McpOperation, value: str) -> None:
        assert member.value == value
        assert McpOperation(value) is member

    def test_the_mcp_operation_has_the_four_read_operations_only(self) -> None:
        assert [member.name for member in McpOperation] == [
            "BOARD_SHOW",
            "DOCTOR",
            "PROGRESS_REPORT",
            "TICKET_STATUS",
        ]

    def test_an_alias_of_a_member_is_refused_by_unique(self) -> None:
        assert len(McpOperation.__members__) == len(list(McpOperation))

    @pytest.mark.parametrize("value", ["ticket-approve", "push", "board-move", "ticket_status"])
    def test_an_operation_that_writes_is_not_a_member(self, value: str) -> None:
        with pytest.raises(ValueError, match=value):
            McpOperation(value)
