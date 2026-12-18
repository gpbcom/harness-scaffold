from __future__ import annotations

import hashlib
import logging
import time
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.file.lock.lock import FileLock
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.exception import SETelemetryBusyError
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


def an_event(command: str = "init") -> TelemetryEvent:
    return TelemetryEvent(command=command, outcome=CommandOutcome.OK, version="1.0.0", system=SystemFamily.LINUX)


def commands(queue: TelemetryQueue) -> List[str]:
    return [event.command for event in queue.read().events]


class TestTelemetryQueue:
    @pytest.fixture
    def home(self, tmp_path: Path) -> Path:
        return tmp_path / "home"

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        return tmp_path / "project"

    @pytest.fixture
    def queue(self, home: Path, project: Path) -> TelemetryQueue:
        return TelemetryQueue(project, home)

    def test_a_machine_with_no_record_gets_no_file_and_no_folder(
        self, tmp_path: Path, queue: TelemetryQueue, home: Path
    ) -> None:
        record = queue.read()
        queue.clear_events()
        queue.remove()

        assert record.consent is None
        assert record.events == []
        assert not home.exists()
        assert sorted(tmp_path.iterdir()) == []

    def test_an_event_added_before_any_consent_is_not_queued(self, queue: TelemetryQueue, home: Path) -> None:
        assert queue.add(an_event()) is False
        assert not home.exists()

    def test_an_event_added_after_a_refusal_is_not_queued(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.REFUSED)

        assert queue.add(an_event()) is False
        assert queue.read().events == []
        assert queue.read().consent == TelemetryConsent.REFUSED

    def test_events_added_after_a_grant_are_kept_in_order_for_a_second_instance(
        self, queue: TelemetryQueue, home: Path, project: Path
    ) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)

        assert queue.add(an_event("one")) is True
        assert queue.add(an_event("two")) is True
        assert commands(TelemetryQueue(project, home)) == ["one", "two"]

    def test_refusing_empties_the_events(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        queue.add(an_event())

        queue.set_consent(TelemetryConsent.REFUSED)

        assert queue.read().events == []

    def test_granting_again_keeps_the_events(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        queue.add(an_event())

        queue.set_consent(TelemetryConsent.GRANTED)

        assert commands(queue) == ["init"]

    def test_a_full_queue_refuses_an_event_and_keeps_its_first_ones(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        for number in range(TelemetryQueue.EVENTS_MAX):
            assert queue.add(an_event(f"c{number}")) is True

        assert queue.add(an_event("late")) is False
        events = commands(queue)
        assert len(events) == TelemetryQueue.EVENTS_MAX
        assert events[0] == "c0"
        assert "late" not in events

    def test_drop_removes_the_first_events_and_keeps_those_added_since(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        for name in ("a", "b", "c"):
            queue.add(an_event(name))

        queue.drop(2)
        queue.add(an_event("d"))

        assert commands(queue) == ["c", "d"]

    def test_drop_above_the_length_empties_the_queue(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        queue.add(an_event())

        queue.drop(10)

        assert queue.read().events == []
        assert queue.read().consent == TelemetryConsent.GRANTED

    def test_clearing_the_events_keeps_the_consent(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        queue.add(an_event())

        queue.clear_events()

        assert queue.read().events == []
        assert queue.read().consent == TelemetryConsent.GRANTED

    def test_removing_deletes_the_record_and_may_run_twice(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)

        queue.remove()
        queue.remove()

        assert not queue.path.exists()
        assert queue.read().consent is None

    @pytest.mark.parametrize("content", ["not json at all", "[1, 2]", '{"consent": "maybe"}', '{"unknown": 1}'])
    def test_a_bad_record_reads_as_an_empty_one_without_a_log_above_info(
        self, queue: TelemetryQueue, content: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        queue.path.parent.mkdir(parents=True)
        queue.path.write_text(content, encoding="utf-8")

        with caplog.at_level(logging.DEBUG):
            record = queue.read()

        assert record.consent is None
        assert record.events == []
        assert [item for item in caplog.records if item.levelno > logging.INFO] == []

    def test_two_projects_have_two_folders_that_hold_nothing_of_their_path(self, tmp_path: Path, home: Path) -> None:
        first = TelemetryQueue(tmp_path / "secret-client" / "app", home)
        second = TelemetryQueue(tmp_path / "other", home)

        assert first.folder != second.folder
        digest = hashlib.sha256(str((tmp_path / "secret-client" / "app").resolve()).encode("utf-8")).hexdigest()
        assert first.folder.name == digest[: TelemetryQueue.DIGEST_LENGTH]
        assert first.folder.parent == home / Path(*TelemetryQueue.FOLDER_PARTS)
        assert "secret-client" not in str(first.folder)
        assert first.path == first.folder / TelemetryQueue.RECORD_NAME

    def test_an_add_gives_up_quickly_while_another_holds_the_lock(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        other = FileLock(queue.folder / TelemetryQueue.LOCK_NAME)
        assert other.try_acquire() is True
        try:
            started = time.monotonic()
            added = queue.add(an_event())
            elapsed_s = time.monotonic() - started
        finally:
            other.release()

        assert added is False
        assert elapsed_s < 5
        assert queue.read().events == []

    def test_setting_the_consent_raises_while_another_holds_the_lock(self, queue: TelemetryQueue) -> None:
        queue.set_consent(TelemetryConsent.GRANTED)
        other = FileLock(queue.folder / TelemetryQueue.LOCK_NAME)
        assert other.try_acquire() is True
        try:
            with pytest.raises(SETelemetryBusyError):
                queue.set_consent(TelemetryConsent.REFUSED)
        finally:
            other.release()

        assert queue.read().consent == TelemetryConsent.GRANTED
