from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus, SinkKind


class TestEnums:
    def test_the_statuses_have_their_values(self) -> None:
        assert FilingStatus.DUPLICATE.value == "duplicate"
        assert FilingStatus.FILED.value == "filed"
        assert FilingStatus.HELD.value == "held"
        assert FilingStatus.NOT_FILED.value == "not-filed"
        assert FilingStatus.REOPENED.value == "reopened"
        assert FilingStatus.SEEN_AGAIN.value == "seen-again"
        assert FilingStatus.UNFILED.value == "unfiled"
        assert FilingStatus.WONT_FIX.value == "wont-fix"

    def test_the_status_enum_has_exactly_its_pinned_members(self) -> None:
        assert sorted(status.value for status in FilingStatus) == [
            "duplicate",
            "filed",
            "held",
            "not-filed",
            "reopened",
            "seen-again",
            "unfiled",
            "wont-fix",
        ]

    def test_the_sink_kinds_have_their_values(self) -> None:
        assert SinkKind.FILE.value == "file"
        assert SinkKind.TOOL.value == "tool"
        assert sorted(kind.value for kind in SinkKind) == ["file", "tool"]

    def test_a_member_is_built_from_its_value(self) -> None:
        assert FilingStatus("seen-again") is FilingStatus.SEEN_AGAIN
        assert SinkKind("tool") is SinkKind.TOOL

    def test_a_member_equals_its_value_string(self) -> None:
        assert FilingStatus.HELD == "held"
        assert SinkKind.FILE == "file"

    @pytest.mark.parametrize("enum", [FilingStatus, SinkKind])
    def test_an_unknown_value_is_refused(self, enum: type) -> None:
        with pytest.raises(ValueError, match="archived"):
            enum("archived")
