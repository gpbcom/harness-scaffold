from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.link.reading.entry.entry import LinkEntry
from hscaffold.model.module.board.view.link.reading.exception import (
    SEInvalidLinkReadingException,
    SELinkReadingDuplicateTicket,
    SELinkReadingInvalidEntries,
    SELinkReadingInvalidWarnings,
)
from hscaffold.model.module.board.view.link.reading.reading import LinkReading


class TestLinkReading:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "entries": [
            {"roadmap-id": "T6.03", "link": {"branch": "feature/tickets", "pull-request": 212, "cell": "found"}},
            {"roadmap-id": "T6.01", "link": {}},
        ],
        "warnings": ["The pull requests could not be read."],
    }

    def test_defaults(self) -> None:
        reading = LinkReading()
        assert reading.entries == []
        assert reading.warnings == []

    def test_full_valid_construction(self) -> None:
        entry = LinkEntry(roadmap_id="T6.03", link=BoardLink(branch="feature/tickets"))
        reading = LinkReading(entries=[entry], warnings=[" No worktree was found. "])
        assert reading.entries == [entry]
        assert reading.warnings == ["No worktree was found."]

    @pytest.mark.parametrize("field", ["entries", "warnings"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert LinkReading.model_validate({field: None}) == LinkReading()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("entries", "T6.03", SELinkReadingInvalidEntries),
            ("entries", 3, SELinkReadingInvalidEntries),
            ("entries", {}, SELinkReadingInvalidEntries),
            ("entries", ["T6.03"], SELinkReadingInvalidEntries),
            ("entries", [None], SELinkReadingInvalidEntries),
            ("warnings", "No worktree was found.", SELinkReadingInvalidWarnings),
            ("warnings", 3, SELinkReadingInvalidWarnings),
            ("warnings", {}, SELinkReadingInvalidWarnings),
            ("warnings", [3], SELinkReadingInvalidWarnings),
            ("warnings", [None], SELinkReadingInvalidWarnings),
            ("warnings", [""], SELinkReadingInvalidWarnings),
            ("warnings", ["No worktree was found.", "   "], SELinkReadingInvalidWarnings),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as raised:
            LinkReading.model_validate({**self.VALID, field: bad})
        assert isinstance(raised.value, SEInvalidLinkReadingException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_two_entries_of_one_ticket_are_refused(self) -> None:
        entries = [{"roadmap-id": "T6.03", "link": {}}, {"roadmap-id": " T6.03 ", "link": {"branch": "develop"}}]
        with pytest.raises(SELinkReadingDuplicateTicket) as raised:
            LinkReading.model_validate({"entries": entries})
        assert isinstance(raised.value, SEInvalidLinkReadingException)

    def test_the_link_of_a_ticket_is_that_of_its_entry(self) -> None:
        link = LinkReading.model_validate(self.VALID).link_of("T6.03")
        assert (link.branch, link.pull_request) == ("feature/tickets", 212)

    def test_the_link_of_an_unknown_ticket_is_empty(self) -> None:
        assert LinkReading.model_validate(self.VALID).link_of("T6.02") == BoardLink()

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LinkReading.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        reading = LinkReading()
        with pytest.raises(ValidationError):
            reading.warnings = []

    def test_round_trip(self) -> None:
        reading = LinkReading.model_validate(self.VALID)
        dumped = reading.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"entries", "warnings"}
        assert set(dumped["entries"][0]) == {"roadmap-id", "link"}
        assert "pull-request" in dumped["entries"][0]["link"]
        assert LinkReading.model_validate(dumped) == reading
        assert LinkReading.model_validate(reading.model_dump()) == reading
