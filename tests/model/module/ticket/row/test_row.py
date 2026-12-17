from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.row.exception import (
    SEInvalidRoadmapTicketRowException,
    SERoadmapTicketRowInvalidDelivers,
    SERoadmapTicketRowInvalidDoneWhen,
    SERoadmapTicketRowInvalidEpic,
    SERoadmapTicketRowInvalidId,
    SERoadmapTicketRowInvalidPhasePage,
    SERoadmapTicketRowInvalidPhaseTitle,
    SERoadmapTicketRowInvalidPrerequisites,
    SERoadmapTicketRowInvalidSprint,
    SERoadmapTicketRowInvalidTitle,
    SERoadmapTicketRowInvalidWhere,
)
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow


def valid_data() -> Dict[str, JsonValue]:
    return {
        "id": "T5.06",
        "title": "Ticket models",
        "phase_title": "P5 Tickets",
        "phase_page": "docs/specs/00-vision/roadmap/phases/p5.md",
        "sprint": "S15",
        "delivers": "The models.",
        "where": "src/hscaffold/model/module/ticket/",
        "done_when": "The tests pass.",
    }


class TestRoadmapTicketRow:
    def test_defaults(self) -> None:
        row = RoadmapTicketRow.model_validate(valid_data())

        assert row.epic is None
        assert row.prerequisites == []
        for name in ("id", "title", "phase_title", "phase_page", "sprint", "delivers", "where", "done_when"):
            assert RoadmapTicketRow.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        row = RoadmapTicketRow(
            id=" T5.06 ",
            title=" Title ",
            phase_title=" P5 Tickets ",
            phase_page=" docs/p5.md ",
            sprint=" S15 ",
            epic=" E5.2 Tickets ",
            delivers=" Delivers ",
            where=" Where ",
            done_when=" Done ",
            prerequisites=[" T5.01 ", "T5.02"],
        )

        assert row.id == "T5.06"
        assert row.title == "Title"
        assert row.phase_title == "P5 Tickets"
        assert row.phase_page == "docs/p5.md"
        assert row.sprint == "S15"
        assert row.epic == "E5.2 Tickets"
        assert row.delivers == "Delivers"
        assert row.where == "Where"
        assert row.done_when == "Done"
        assert row.prerequisites == ["T5.01", "T5.02"]

    @pytest.mark.parametrize(("field", "default"), [("epic", None), ("prerequisites", [])])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        assert getattr(RoadmapTicketRow.model_validate(data), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SERoadmapTicketRowInvalidId),
            ("id", "T5.6", SERoadmapTicketRowInvalidId),
            ("id", "K05.06", SERoadmapTicketRowInvalidId),
            ("id", 5, SERoadmapTicketRowInvalidId),
            ("id", None, SERoadmapTicketRowInvalidId),
            ("title", "", SERoadmapTicketRowInvalidTitle),
            ("title", "  ", SERoadmapTicketRowInvalidTitle),
            ("title", 5, SERoadmapTicketRowInvalidTitle),
            ("phase_title", "", SERoadmapTicketRowInvalidPhaseTitle),
            ("phase_title", "  ", SERoadmapTicketRowInvalidPhaseTitle),
            ("phase_title", 5, SERoadmapTicketRowInvalidPhaseTitle),
            ("phase_page", "", SERoadmapTicketRowInvalidPhasePage),
            ("phase_page", "  ", SERoadmapTicketRowInvalidPhasePage),
            ("phase_page", 5, SERoadmapTicketRowInvalidPhasePage),
            ("sprint", "", SERoadmapTicketRowInvalidSprint),
            ("sprint", "  ", SERoadmapTicketRowInvalidSprint),
            ("sprint", 5, SERoadmapTicketRowInvalidSprint),
            ("epic", "", SERoadmapTicketRowInvalidEpic),
            ("epic", "  ", SERoadmapTicketRowInvalidEpic),
            ("epic", 5, SERoadmapTicketRowInvalidEpic),
            ("delivers", "", SERoadmapTicketRowInvalidDelivers),
            ("delivers", "  ", SERoadmapTicketRowInvalidDelivers),
            ("delivers", 5, SERoadmapTicketRowInvalidDelivers),
            ("where", "", SERoadmapTicketRowInvalidWhere),
            ("where", "  ", SERoadmapTicketRowInvalidWhere),
            ("where", 5, SERoadmapTicketRowInvalidWhere),
            ("done_when", "", SERoadmapTicketRowInvalidDoneWhen),
            ("done_when", "  ", SERoadmapTicketRowInvalidDoneWhen),
            ("done_when", 5, SERoadmapTicketRowInvalidDoneWhen),
            ("prerequisites", "T5.01", SERoadmapTicketRowInvalidPrerequisites),
            ("prerequisites", ["T5.01", "T5.01"], SERoadmapTicketRowInvalidPrerequisites),
            ("prerequisites", ["K01"], SERoadmapTicketRowInvalidPrerequisites),
            ("prerequisites", ["T5.1"], SERoadmapTicketRowInvalidPrerequisites),
            ("prerequisites", [""], SERoadmapTicketRowInvalidPrerequisites),
            ("prerequisites", [5], SERoadmapTicketRowInvalidPrerequisites),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            RoadmapTicketRow.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RoadmapTicketRow.model_validate(data)

    def test_round_trip(self) -> None:
        row = RoadmapTicketRow.model_validate({**valid_data(), "epic": "E5.2 Tickets", "prerequisites": ["T5.01"]})

        assert RoadmapTicketRow.model_validate(row.model_dump()) == row
        assert RoadmapTicketRow.model_validate_json(row.model_dump_json()) == row

    @pytest.mark.parametrize(
        "exception",
        [
            SERoadmapTicketRowInvalidDelivers,
            SERoadmapTicketRowInvalidDoneWhen,
            SERoadmapTicketRowInvalidEpic,
            SERoadmapTicketRowInvalidId,
            SERoadmapTicketRowInvalidPhasePage,
            SERoadmapTicketRowInvalidPhaseTitle,
            SERoadmapTicketRowInvalidPrerequisites,
            SERoadmapTicketRowInvalidSprint,
            SERoadmapTicketRowInvalidTitle,
            SERoadmapTicketRowInvalidWhere,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRoadmapTicketRowException)
        assert issubclass(SEInvalidRoadmapTicketRowException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        row = RoadmapTicketRow.model_validate(valid_data())

        with pytest.raises(ValidationError):
            row.title = "Other"

    def test_the_id_pattern_is_pinned(self) -> None:
        assert RoadmapTicketRow.ID_PATTERN == r"^T\d+\.\d{2}$"
