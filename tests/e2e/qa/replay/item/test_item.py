from __future__ import annotations

# Standard library imports
import asyncio
from logging import ERROR
from pathlib import Path
from typing import ClassVar, List, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRefusedError,
    SEProjectToolUnreachableError,
)
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.replay import replay as replay_module
from hscaffold.module.qa.replay.exception import SEReplayError, SEReplayItemUnreadable
from hscaffold.module.qa.replay.item.item import ReplayItem
from tests.e2e.qa.replay.item.stand_in_tool import StandInTool


class TestReplayItem:
    REFERENCE: ClassVar[str] = "42"
    FINGERPRINT: ClassVar[str] = "bug-5c0d2f19a7e3b641"
    OTHER: ClassVar[str] = "ux-0123456789abcdef"
    PLAIN_TITLE: ClassVar[str] = "Private words of a title"

    def _item(self, title: str, labels: Optional[List[str]] = None) -> BoardItem:
        return BoardItem(
            roadmap_id="ISSUE",
            kind=BoardItemKind.TICKET,
            title=title,
            tool_id=self.REFERENCE,
            labels=labels or [],
        )

    def _assert_only_read(self, tool: StandInTool) -> None:
        assert tool.reads == [self.REFERENCE]
        assert tool.others == []

    def test_the_replay_hands_nothing_to_a_thread(self) -> None:
        source = Path(replay_module.__file__).read_text(encoding="utf-8")
        assert "to_thread" not in source

    def test_the_fingerprint_label_gives_the_fingerprint(self) -> None:
        tool = StandInTool(self._item(self.PLAIN_TITLE, ["qa-fp-" + self.FINGERPRINT, "bug"]))
        assert asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE)) == self.FINGERPRINT
        self._assert_only_read(tool)

    def test_the_label_wins_over_the_title(self) -> None:
        tool = StandInTool(self._item(f"{self.OTHER} high REQ-1: Text", ["bug", "qa-fp-" + self.FINGERPRINT]))
        assert asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE)) == self.FINGERPRINT

    def test_a_label_without_a_fingerprint_is_passed_over(self) -> None:
        labels = ["qa-fp-nothing", "qa-fp-" + self.FINGERPRINT]
        tool = StandInTool(self._item(self.PLAIN_TITLE, labels))
        assert asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE)) == self.FINGERPRINT

    @pytest.mark.parametrize("labels", [[], ["bug"], ["qa-fp-nothing"]])
    def test_without_a_fingerprint_label_the_first_word_of_the_title_gives_it(self, labels: List[str]) -> None:
        tool = StandInTool(self._item(f"{self.FINGERPRINT} high REQ-1: Text", labels))
        assert asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE)) == self.FINGERPRINT
        self._assert_only_read(tool)

    def test_a_custom_label_prefix_is_used(self) -> None:
        labels = ["qa-fp-" + self.OTHER, "fp:" + self.FINGERPRINT]
        tool = StandInTool(self._item(self.PLAIN_TITLE, labels))
        assert asyncio.run(ReplayItem(tool, label_prefix="fp:").fingerprint(self.REFERENCE)) == self.FINGERPRINT
        self._assert_only_read(tool)

    @pytest.mark.parametrize(
        ("title", "labels"),
        [
            ("Private words of a title", []),
            ("Private words of a title", ["bug", "qa-fp-nothing"]),
            ("Private words of a title", ["bug-5c0d2f19a7e3b641"]),
            ("Private bug-5c0d2f19a7e3b641 is not first", []),
            ("bug-5c0d2f19a7e3b6 is too short", []),
        ],
    )
    def test_an_item_without_a_fingerprint_is_refused_and_its_title_is_not_logged(
        self, title: str, labels: List[str], caplog: pytest.LogCaptureFixture
    ) -> None:
        tool = StandInTool(self._item(title, labels))
        with pytest.raises(SEReplayItemUnreadable):
            asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE))
        assert any(record.levelno == ERROR for record in caplog.records)
        assert title not in caplog.text
        self._assert_only_read(tool)

    def test_a_degraded_read_is_refused(self, caplog: pytest.LogCaptureFixture) -> None:
        tool = StandInTool(
            Degradation(adapter="none", operation="read_item", reason="No tool is set.", instead="Set one.")
        )
        with pytest.raises(SEReplayItemUnreadable):
            asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE))
        assert any(record.levelno == ERROR for record in caplog.records)
        self._assert_only_read(tool)

    @pytest.mark.parametrize("error_type", [SEProjectToolRefusedError, SEProjectToolUnreachableError])
    def test_a_failed_read_is_refused_and_keeps_its_cause(
        self, error_type: Type[SEProjectToolError], caplog: pytest.LogCaptureFixture
    ) -> None:
        failure = error_type("none", "read_item", "The item is not found.", "Check the reference.")
        tool = StandInTool(failure)
        with pytest.raises(SEReplayItemUnreadable) as caught:
            asyncio.run(ReplayItem(tool).fingerprint(self.REFERENCE))
        assert caught.value.__cause__ is failure
        assert any(record.levelno == ERROR for record in caplog.records)
        self._assert_only_read(tool)

    def test_the_refusal_is_a_replay_error_of_the_fleet(self) -> None:
        error = SEReplayItemUnreadable("The item carries no fingerprint.", "Give the fingerprint itself.")
        assert isinstance(error, SEReplayError)
        assert isinstance(error, SEQaError)
        assert SEReplayError.EXIT_CODE is ExitCode.FAILURE
        assert error.EXIT_CODE is ExitCode.FAILURE
