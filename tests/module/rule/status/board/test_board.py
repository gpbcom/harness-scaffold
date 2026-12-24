from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.rule.status.count.count import TicketStateCount
from hscaffold.module.rule.status.board.board import BoardCountFile


class TestBoardCountFile:
    STATES: ClassVar[List[str]] = ["backlog", "ready", "planned", "running", "in-review", "done"]

    def _write(self, git_dir: Path, content: str) -> None:
        path = git_dir / BoardCountFile.RELATIVE_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _write_items(self, git_dir: Path, items: List[Dict[str, JsonValue]]) -> None:
        self._write(git_dir, json.dumps({"items": items}))

    def _counts(self, git_dir: Path) -> Optional[List[TicketStateCount]]:
        return BoardCountFile(git_dir).counts()

    def _expected(self, **numbers: int) -> List[TicketStateCount]:
        return [
            TicketStateCount(state=TicketState(name), count=numbers.get(name.replace("-", "_"), 0))
            for name in self.STATES
        ]

    def test_the_relative_path_is_the_cache_of_the_clone(self) -> None:
        assert BoardCountFile.RELATIVE_PATH == "hscaffold/board-items.json"

    def test_a_missing_file_gives_none_and_no_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.WARNING):
            assert self._counts(tmp_path) is None
        assert [record for record in caplog.records if record.levelno >= logging.WARNING] == []

    def test_every_ticket_is_counted_in_its_state_in_the_fixed_order(self, tmp_path: Path) -> None:
        self._write_items(
            tmp_path,
            [
                {"kind": "ticket", "column": "backlog"},
                {"kind": "ticket", "column": "backlog"},
                {"kind": "ticket", "column": "in-review"},
                {"kind": "ticket", "column": "done"},
            ],
        )
        counts = self._counts(tmp_path)
        assert counts == self._expected(backlog=2, in_review=1, done=1)
        assert counts is not None
        assert [item.state.value for item in counts] == self.STATES

    def test_epics_and_phases_are_not_counted(self, tmp_path: Path) -> None:
        self._write_items(
            tmp_path,
            [
                {"kind": "phase", "column": "running"},
                {"kind": "epic", "column": "running"},
                {"kind": "epic", "column": "done"},
                {"kind": "ticket", "column": "running"},
            ],
        )
        counts = self._counts(tmp_path)
        assert counts is not None
        assert counts == self._expected(running=1)
        assert sum(item.count for item in counts) == 1

    def test_a_column_outside_the_six_states_is_left_out(self, tmp_path: Path) -> None:
        self._write_items(
            tmp_path,
            [{"kind": "ticket", "column": "archived"}, {"kind": "ticket", "column": "ready"}],
        )
        counts = self._counts(tmp_path)
        assert counts is not None
        assert counts == self._expected(ready=1)
        assert sum(item.count for item in counts) == 1

    def test_an_empty_board_gives_six_zeros(self, tmp_path: Path) -> None:
        self._write_items(tmp_path, [])
        assert self._counts(tmp_path) == self._expected()

    @pytest.mark.parametrize(
        "content",
        [
            "{not json",
            "",
            "[]",
            '{"items": "none"}',
        ],
    )
    def test_a_file_that_cannot_be_read_gives_none_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, content: str
    ) -> None:
        self._write(tmp_path, content)
        with caplog.at_level(logging.WARNING):
            assert self._counts(tmp_path) is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_binary_file_gives_none_with_a_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        path = tmp_path / BoardCountFile.RELATIVE_PATH
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\xff\xfe\x00\x80")
        with caplog.at_level(logging.WARNING):
            assert self._counts(tmp_path) is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_reading_twice_gives_the_same_counts_and_changes_nothing(self, tmp_path: Path) -> None:
        self._write_items(tmp_path, [{"kind": "ticket", "column": "done"}])
        before = (tmp_path / BoardCountFile.RELATIVE_PATH).read_bytes()
        assert self._counts(tmp_path) == self._counts(tmp_path)
        assert (tmp_path / BoardCountFile.RELATIVE_PATH).read_bytes() == before
