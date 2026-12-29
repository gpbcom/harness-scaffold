from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.mcp.progress.exception import (
    SEInvalidTicketProgressException,
    SETicketProgressInvalidAssumptions,
    SETicketProgressInvalidEvents,
    SETicketProgressInvalidFollowUps,
    SETicketProgressInvalidTicket,
)
from hscaffold.model.module.mcp.progress.progress import TicketProgress


class TestTicketProgress:
    def test_defaults(self) -> None:
        progress = TicketProgress(ticket="T9.35")

        assert progress.assumptions == []
        assert progress.events == []
        assert progress.follow_ups == []

    def test_full_valid_construction(self) -> None:
        progress = TicketProgress.model_validate(
            {
                "ticket": " T9.35 ",
                "assumptions": [" One. "],
                "events": ["Two.", "Three."],
                "follow-ups": ["Four."],
            }
        )

        assert progress.ticket == "T9.35"
        assert progress.assumptions == ["One."]
        assert progress.events == ["Two.", "Three."]
        assert progress.follow_ups == ["Four."]

    def test_the_follow_ups_load_by_their_name(self) -> None:
        progress = TicketProgress.model_validate({"ticket": "T9.35", "follow_ups": ["Four."]})

        assert progress.follow_ups == ["Four."]

    def test_the_follow_ups_dump_by_their_alias(self) -> None:
        dumped = TicketProgress.model_validate({"ticket": "T9.35", "follow-ups": ["Four."]}).model_dump(by_alias=True)

        assert dumped["follow-ups"] == ["Four."]
        assert "follow_ups" not in dumped

    @pytest.mark.parametrize(
        ("field", "attribute"),
        [("assumptions", "assumptions"), ("events", "events"), ("follow-ups", "follow_ups")],
    )
    def test_none_becomes_the_default(self, field: str, attribute: str) -> None:
        progress = TicketProgress.model_validate({"ticket": "T9.35", field: None})

        assert getattr(progress, attribute) == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", None, SETicketProgressInvalidTicket),
            ("ticket", "", SETicketProgressInvalidTicket),
            ("ticket", "../x", SETicketProgressInvalidTicket),
            ("ticket", "T1.01/../..", SETicketProgressInvalidTicket),
            ("ticket", "T9", SETicketProgressInvalidTicket),
            ("ticket", 9, SETicketProgressInvalidTicket),
            ("ticket", True, SETicketProgressInvalidTicket),
            ("assumptions", "One.", SETicketProgressInvalidAssumptions),
            ("assumptions", [""], SETicketProgressInvalidAssumptions),
            ("assumptions", [True], SETicketProgressInvalidAssumptions),
            ("events", "Two.", SETicketProgressInvalidEvents),
            ("events", ["  "], SETicketProgressInvalidEvents),
            ("events", [3], SETicketProgressInvalidEvents),
            ("follow-ups", "Four.", SETicketProgressInvalidFollowUps),
            ("follow-ups", [None], SETicketProgressInvalidFollowUps),
            ("follow-ups", [True], SETicketProgressInvalidFollowUps),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidTicketProgressException]
    ) -> None:
        with pytest.raises(exception):
            TicketProgress.model_validate({"ticket": "T9.35", field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TicketProgress.model_validate({"ticket": "T9.35", "timings": []})

    def test_round_trip(self) -> None:
        progress = TicketProgress.model_validate(
            {"ticket": "T9.35", "assumptions": ["One."], "events": ["Two."], "follow-ups": ["Four."]}
        )

        assert TicketProgress.model_validate(progress.model_dump()) == progress
        assert TicketProgress.model_validate(progress.model_dump(by_alias=True)) == progress
        assert TicketProgress.model_validate_json(progress.model_dump_json(by_alias=True)) == progress

    def test_the_model_is_frozen(self) -> None:
        progress = TicketProgress(ticket="T9.35")

        with pytest.raises(ValidationError):
            progress.ticket = "T9.36"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidTicketProgressException, SEInvalidModelException)
