from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import BoardDataSource
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.screen.exception import (
    SEBoardScreenDuplicatePhase,
    SEBoardScreenInvalidAdvice,
    SEBoardScreenInvalidDataAge,
    SEBoardScreenInvalidPhases,
    SEBoardScreenInvalidProject,
    SEBoardScreenInvalidSource,
    SEBoardScreenInvalidTool,
    SEBoardScreenInvalidToolUnread,
    SEBoardScreenInvalidWarnings,
    SEInvalidBoardScreenException,
)
from hscaffold.model.module.board.view.screen.screen import BoardScreen


class TestBoardScreen:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "project": "PROJECT",
        "tool": "github-projects",
        "source": "cache",
        "data_age_s": 120,
        "tool_unread": True,
        "phases": [
            {
                "roadmap_id": "P5",
                "title": "Orchestrator and tickets",
                "tickets": [{"roadmap_id": "T5.01", "title": "Start", "state": "done"}],
            },
            {
                "roadmap_id": "P6",
                "title": "Board, GitFlow and release",
                "tickets": [
                    {"roadmap_id": "T6.01", "title": "Board", "state": "done"},
                    {"roadmap_id": "T6.03", "title": "Terminal", "state": "running"},
                ],
            },
        ],
        "warnings": ["The tool could not be read."],
        "advice": ["Ready now: T6.05."],
    }

    def test_defaults(self) -> None:
        screen = BoardScreen(project="PROJECT")
        assert (screen.tool, screen.source, screen.data_age_s) == (None, BoardDataSource.FILES, None)
        assert (screen.tool_unread, screen.phases, screen.warnings, screen.advice) == (False, [], [], [])
        assert (BoardScreen.ADVICE_MAX, BoardScreen.DATA_AGE_S_MIN) == (3, 0)
        assert BoardScreen.REQUIRED == {"project": "project"}

    def test_full_valid_construction(self) -> None:
        block = BoardPhaseBlock(roadmap_id="P6", title="Board")
        screen = BoardScreen(
            project=" PROJECT ",
            tool=" jira ",
            source=BoardDataSource.LIVE,
            data_age_s=0,
            tool_unread=False,
            phases=[block],
            warnings=[" Careful. "],
            advice=[" One. ", "Two.", "Three."],
        )
        assert (screen.project, screen.tool, screen.source) == ("PROJECT", "jira", BoardDataSource.LIVE)
        assert (screen.data_age_s, screen.tool_unread, screen.phases) == (0, False, [block])
        assert (screen.warnings, screen.advice) == (["Careful."], ["One.", "Two.", "Three."])

    def test_a_state_is_counted_across_every_phase(self) -> None:
        screen = BoardScreen.model_validate(self.VALID)
        assert screen.count(TicketState.DONE) == 2
        assert screen.count(TicketState.RUNNING) == 1
        assert screen.count(TicketState.BACKLOG) == 0

    def test_two_phases_of_one_identifier_are_refused(self) -> None:
        blocks = [BoardPhaseBlock(roadmap_id="P6", title="Board"), BoardPhaseBlock(roadmap_id="P6", title="Again")]
        with pytest.raises(SEBoardScreenDuplicatePhase):
            BoardScreen(project="PROJECT", phases=blocks)

    def test_more_advice_lines_than_the_maximum_are_refused(self) -> None:
        lines = [f"Line {number}." for number in range(BoardScreen.ADVICE_MAX + 1)]
        with pytest.raises(SEBoardScreenInvalidAdvice):
            BoardScreen(project="PROJECT", advice=lines)

    @pytest.mark.parametrize("field", ["tool", "source", "data_age_s", "tool_unread", "phases", "warnings", "advice"])
    def test_none_becomes_the_default(self, field: str) -> None:
        screen = BoardScreen.model_validate({**self.VALID, field: None})
        assert getattr(screen, field) == getattr(BoardScreen(project="PROJECT"), field)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("project", None, SEBoardScreenInvalidProject),
            ("project", "", SEBoardScreenInvalidProject),
            ("project", "   ", SEBoardScreenInvalidProject),
            ("project", 3, SEBoardScreenInvalidProject),
            ("tool", "", SEBoardScreenInvalidTool),
            ("tool", 3, SEBoardScreenInvalidTool),
            ("source", "lost", SEBoardScreenInvalidSource),
            ("source", "LIVE", SEBoardScreenInvalidSource),
            ("source", 3, SEBoardScreenInvalidSource),
            ("data_age_s", -1, SEBoardScreenInvalidDataAge),
            ("data_age_s", True, SEBoardScreenInvalidDataAge),
            ("data_age_s", 1.5, SEBoardScreenInvalidDataAge),
            ("data_age_s", "old", SEBoardScreenInvalidDataAge),
            ("tool_unread", "maybe", SEBoardScreenInvalidToolUnread),
            ("tool_unread", 3, SEBoardScreenInvalidToolUnread),
            ("phases", 3, SEBoardScreenInvalidPhases),
            ("phases", "P6", SEBoardScreenInvalidPhases),
            ("phases", [3], SEBoardScreenInvalidPhases),
            ("warnings", "Careful.", SEBoardScreenInvalidWarnings),
            ("warnings", [3], SEBoardScreenInvalidWarnings),
            ("warnings", [""], SEBoardScreenInvalidWarnings),
            ("warnings", ["   "], SEBoardScreenInvalidWarnings),
            ("advice", "Ready.", SEBoardScreenInvalidAdvice),
            ("advice", [3], SEBoardScreenInvalidAdvice),
            ("advice", [""], SEBoardScreenInvalidAdvice),
            ("advice", ["   "], SEBoardScreenInvalidAdvice),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardScreen.model_validate({**self.VALID, field: bad})

    def test_a_missing_project_is_refused(self) -> None:
        with pytest.raises(SEBoardScreenInvalidProject):
            BoardScreen.model_validate({})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardScreen.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        screen = BoardScreen(project="PROJECT")
        with pytest.raises(ValidationError):
            screen.project = "Other"

    def test_round_trip(self) -> None:
        screen = BoardScreen.model_validate(self.VALID)
        dumped = screen.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {
            "project",
            "tool",
            "source",
            "data-age-s",
            "tool-unread",
            "phases",
            "warnings",
            "advice",
        }
        assert dumped["phases"][1]["tickets"][1]["blocked-by"] == []
        assert dumped["phases"][1]["tickets"][1]["link"]["checks-failed"] == 0
        assert BoardScreen.model_validate(dumped) == screen
        assert BoardScreen.model_validate(screen.model_dump()) == screen

    @pytest.mark.parametrize(
        "exception",
        [
            SEBoardScreenDuplicatePhase,
            SEBoardScreenInvalidAdvice,
            SEBoardScreenInvalidDataAge,
            SEBoardScreenInvalidPhases,
            SEBoardScreenInvalidProject,
            SEBoardScreenInvalidSource,
            SEBoardScreenInvalidTool,
            SEBoardScreenInvalidToolUnread,
            SEBoardScreenInvalidWarnings,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBoardScreenException)
        assert issubclass(SEInvalidBoardScreenException, SEInvalidModelException)
