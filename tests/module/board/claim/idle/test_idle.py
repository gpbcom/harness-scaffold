from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.module.board.claim.idle.idle import IdleClaim

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)


def a_record(days_ago: int = 10) -> ClaimRecord:
    moment = NOW - timedelta(days=days_ago)
    return ClaimRecord(
        ticket="T6.09", person="ana", verified=ClaimVerification.STATED, claimed_at=moment, last_activity_at=moment
    )


def an_item(column: TicketState = TicketState.RUNNING, pull_request: str = "") -> BoardItem:
    return BoardItem(
        roadmap_id="T6.09",
        kind=BoardItemKind.TICKET,
        title="Claim a ticket",
        tool_id="9",
        column=column,
        pull_request=pull_request or None,
    )


def a_progress_file(root: Path, moment: datetime) -> Path:
    path = root / "docs" / "tickets" / "T6.09" / "PROGRESS.md"
    path.parent.mkdir(parents=True)
    path.write_text("progress\n", encoding="utf-8")
    os.utime(path, (moment.timestamp(), moment.timestamp()))
    return path


class TestIdleClaim:
    def test_a_claim_past_the_idle_days_is_idle(self, tmp_path: Path) -> None:
        assert IdleClaim(tmp_path, 7).is_idle(a_record(10), an_item(), NOW)

    def test_a_claim_within_the_idle_days_is_not_idle(self, tmp_path: Path) -> None:
        assert not IdleClaim(tmp_path, 7).is_idle(a_record(3), an_item(), NOW)

    def test_a_claim_exactly_at_the_idle_days_is_not_idle(self, tmp_path: Path) -> None:
        assert not IdleClaim(tmp_path, 7).is_idle(a_record(7), an_item(), NOW)

    def test_without_a_progress_file_the_last_activity_is_the_record_time(self, tmp_path: Path) -> None:
        record = a_record(10)
        assert IdleClaim(tmp_path, 7).last_activity(record) == record.last_activity_at

    def test_a_newer_progress_file_resets_the_time(self, tmp_path: Path) -> None:
        moment = NOW - timedelta(days=1)
        a_progress_file(tmp_path, moment)
        idle = IdleClaim(tmp_path, 7)
        assert idle.last_activity(a_record(10)) == moment
        assert not idle.is_idle(a_record(10), an_item(), NOW)

    def test_an_older_progress_file_changes_nothing(self, tmp_path: Path) -> None:
        a_progress_file(tmp_path, NOW - timedelta(days=30))
        record = a_record(2)
        assert IdleClaim(tmp_path, 7).last_activity(record) == record.last_activity_at

    def test_zero_idle_days_is_never_idle(self, tmp_path: Path) -> None:
        assert not IdleClaim(tmp_path, 0).is_idle(a_record(1000), an_item(), NOW)

    def test_an_item_in_review_is_never_idle(self, tmp_path: Path) -> None:
        assert not IdleClaim(tmp_path, 7).is_idle(a_record(10), an_item(column=TicketState.IN_REVIEW), NOW)

    def test_an_item_with_a_pull_request_is_never_idle(self, tmp_path: Path) -> None:
        assert not IdleClaim(tmp_path, 7).is_idle(a_record(10), an_item(pull_request="#212"), NOW)

    @pytest.mark.parametrize("state", [TicketState.READY, TicketState.RUNNING, TicketState.PLANNED])
    def test_an_item_in_another_column_without_a_pull_request_can_be_idle(
        self, tmp_path: Path, state: TicketState
    ) -> None:
        assert IdleClaim(tmp_path, 7).is_idle(a_record(10), an_item(column=state), NOW)
