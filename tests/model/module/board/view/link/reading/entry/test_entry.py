from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.link.reading.entry.entry import LinkEntry
from hscaffold.model.module.board.view.link.reading.entry.exception import (
    SEInvalidLinkEntryException,
    SELinkEntryInvalidLink,
    SELinkEntryInvalidRoadmapId,
)


class TestLinkEntry:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "roadmap-id": "T6.03",
        "link": {"branch": "feature/tickets", "pull-request": 212, "cell": "found"},
    }

    def test_defaults(self) -> None:
        entry = LinkEntry.model_validate({"roadmap-id": "T6.03", "link": {}})
        assert entry.link == BoardLink()

    def test_full_valid_construction(self) -> None:
        link = BoardLink(branch="feature/tickets", pull_request=212, cell=PullRequestCell.FOUND)
        entry = LinkEntry(roadmap_id=" T6.03 ", link=link)
        assert entry.roadmap_id == "T6.03"
        assert entry.link == link

    def test_a_dictionary_is_read_as_a_board_link(self) -> None:
        link = LinkEntry.model_validate(self.VALID).link
        assert isinstance(link, BoardLink)
        assert (link.pull_request, link.cell) == (212, PullRequestCell.FOUND)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("roadmap-id", SELinkEntryInvalidRoadmapId), ("link", SELinkEntryInvalidLink)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            LinkEntry.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("roadmap-id", SELinkEntryInvalidRoadmapId), ("link", SELinkEntryInvalidLink)],
    )
    def test_a_missing_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        values = {name: value for name, value in self.VALID.items() if name != field}
        with pytest.raises(exception):
            LinkEntry.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("roadmap-id", "", SELinkEntryInvalidRoadmapId),
            ("roadmap-id", "X1", SELinkEntryInvalidRoadmapId),
            ("roadmap-id", "T6.3", SELinkEntryInvalidRoadmapId),
            ("roadmap-id", 3, SELinkEntryInvalidRoadmapId),
            ("link", "", SELinkEntryInvalidLink),
            ("link", "feature/tickets", SELinkEntryInvalidLink),
            ("link", 212, SELinkEntryInvalidLink),
            ("link", [], SELinkEntryInvalidLink),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as raised:
            LinkEntry.model_validate({**self.VALID, field: bad})
        assert isinstance(raised.value, SEInvalidLinkEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LinkEntry.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        entry = LinkEntry.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            entry.link = BoardLink()

    def test_round_trip(self) -> None:
        entry = LinkEntry.model_validate(self.VALID)
        dumped = entry.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"roadmap-id", "link"}
        assert set(dumped["link"]) == {"worktree", "branch", "pull-request", "cell", "checks-failed"}
        assert LinkEntry.model_validate(dumped) == entry
        assert LinkEntry.model_validate(entry.model_dump()) == entry
