from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolUnreachableError
from hscaffold.module.board.column.column import BoardColumn
from tests.module.board.column.stand_in_tool import StandInTool

DEFAULT_NAMES = {
    "backlog": "Backlog",
    "ready": "Ready",
    "planned": "Planned",
    "running": "Running",
    "in_review": "In review",
    "done": "Done",
}


class TestBoardColumn:
    def _config(self, columns: Optional[Dict[str, JsonValue]] = None) -> HarnessConfig:
        project_management: Dict[str, JsonValue] = {"tool": "github-projects"}
        if columns is not None:
            project_management["columns"] = columns
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "plain"},
                "project-management": project_management,
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def test_a_configuration_without_columns_gives_the_six_default_names(self) -> None:
        mapping = BoardColumn().mapping(self._config())

        assert mapping == ColumnMapping(**DEFAULT_NAMES)

    def test_a_written_columns_section_gives_its_names(self) -> None:
        columns: Dict[str, JsonValue] = {
            "backlog": "Ideas",
            "ready": "To do",
            "planned": "Planned work",
            "running": "Doing",
            "in-review": "Review",
            "done": "Shipped",
        }

        mapping = BoardColumn().mapping(self._config(columns))

        assert mapping == ColumnMapping(
            backlog="Ideas",
            ready="To do",
            planned="Planned work",
            running="Doing",
            in_review="Review",
            done="Shipped",
        )

    def test_two_states_may_be_mapped_to_one_column(self) -> None:
        mapping = BoardColumn().mapping(self._config({"planned": "Doing", "running": "Doing"}))

        assert mapping.column_for(TicketState.PLANNED) == "Doing"
        assert mapping.column_for(TicketState.RUNNING) == "Doing"
        assert mapping.column_for(TicketState.BACKLOG) == "Backlog"

    @pytest.mark.parametrize("state", ColumnMapping.STATES)
    def test_a_state_whose_column_the_tool_lacks_is_answered_with_the_column(self, state: TicketState) -> None:
        tool = StandInTool()
        tool.missing = [state]
        mapping = ColumnMapping(**DEFAULT_NAMES)

        assert asyncio.run(BoardColumn().missing(tool, mapping, state)) == mapping.column_for(state)

    @pytest.mark.parametrize("missing", [[], [TicketState.DONE, TicketState.READY]])
    def test_a_state_whose_column_the_tool_has_is_answered_with_none(self, missing: List[TicketState]) -> None:
        tool = StandInTool()
        tool.missing = missing

        assert asyncio.run(BoardColumn().missing(tool, ColumnMapping(**DEFAULT_NAMES), TicketState.RUNNING)) is None

    def test_an_unreachable_tool_is_not_hidden(self) -> None:
        tool = StandInTool()
        tool.unreachable = True

        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(BoardColumn().missing(tool, ColumnMapping(**DEFAULT_NAMES), TicketState.RUNNING))
