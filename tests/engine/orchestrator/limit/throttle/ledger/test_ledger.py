from __future__ import annotations

import logging
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, Optional
from uuid import uuid4

import pytest

from hscaffold.core.file.lock.exception import SELockTimeoutError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.engine.orchestrator.limit.throttle.exception import SEThrottleFolderError
from hscaffold.engine.orchestrator.limit.throttle.ledger.ledger import ThrottleLedger
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot


class TestThrottleLedger:
    MOMENT: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)
    HOLD_A_SLOT: ClassVar[str] = """\
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from hscaffold.engine.orchestrator.limit.throttle.ledger.ledger import ThrottleLedger
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot

ledger = ThrottleLedger(Path(sys.argv[1]))
ledger.lock()
ledger.add_slot(ThrottleSlot(slot_id=uuid4().hex, repository="child", task="K01", taken_at=datetime.now(UTC)))
ledger.unlock()
print("ready", flush=True)
time.sleep(60)
"""
    REGISTER: ClassVar[str] = """\
import sys
import time
from pathlib import Path
from hscaffold.engine.orchestrator.limit.throttle.ledger.ledger import ThrottleLedger
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig

ledger = ThrottleLedger(Path(sys.argv[1]))
ledger.lock()
ledger.register("child", OrchestratorThrottleConfig.model_validate({"max-running": 2}))
ledger.unlock()
print("ready", flush=True)
time.sleep(60)
"""

    def a_slot(self, taken_at: Optional[datetime] = None, slot_id: str = "") -> ThrottleSlot:
        return ThrottleSlot(
            slot_id=slot_id if slot_id else uuid4().hex,
            repository="repository",
            run="T1.01",
            task="K01",
            taken_at=taken_at if taken_at else self.MOMENT,
        )

    def a_child(self, script: str, folder: Path) -> subprocess.Popen[str]:
        child = subprocess.Popen([sys.executable, "-c", script, str(folder)], stdout=subprocess.PIPE, text=True)
        assert child.stdout is not None
        assert child.stdout.readline().strip() == "ready"
        return child

    def end(self, child: subprocess.Popen[str]) -> None:
        child.kill()
        child.wait()
        if child.stdout is not None:
            child.stdout.close()

    def comes_true_within_a_second(self, condition: Callable[[], bool]) -> bool:
        deadline = time.monotonic() + 1.0
        while not condition():
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.02)
        return True

    def test_nothing_is_created_on_construction(self, tmp_path: Path) -> None:
        folder = tmp_path / "throttle"
        ledger = ThrottleLedger(folder)
        assert ledger.folder == folder
        assert not folder.exists()

    def test_lock_creates_the_folder_and_the_lock_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "throttle"
        ledger = ThrottleLedger(folder)
        ledger.lock()
        try:
            assert (folder / "throttle.lock").is_file()
        finally:
            ledger.unlock()

    def test_a_second_ledger_cannot_lock_until_the_first_unlocks(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(ThrottleLedger, "LOCK_TIMEOUT_S", 0.3)
        first = ThrottleLedger(tmp_path)
        second = ThrottleLedger(tmp_path)
        first.lock()
        try:
            with pytest.raises(SELockTimeoutError):
                second.lock()
        finally:
            first.unlock()
        second.lock()
        second.unlock()

    def test_unlock_does_nothing_when_the_lock_is_not_held(self, tmp_path: Path) -> None:
        folder = tmp_path / "throttle"
        ThrottleLedger(folder).unlock()
        assert not folder.exists()

    def test_an_added_slot_is_live_for_its_ledger_and_for_another_one(self, tmp_path: Path) -> None:
        ledger = ThrottleLedger(tmp_path)
        slot = self.a_slot()
        ledger.add_slot(slot)
        try:
            assert ledger.live_slots() == [slot]
            assert ThrottleLedger(tmp_path).live_slots() == [slot]
            assert (tmp_path / "slots" / f"{slot.slot_id}.json").is_file()
            assert (tmp_path / "slots" / f"{slot.slot_id}.lock").is_file()
        finally:
            ledger.remove_slot(f"{slot.slot_id}")

    def test_live_slots_are_sorted_by_time_then_by_id(self, tmp_path: Path) -> None:
        ledger = ThrottleLedger(tmp_path)
        late = self.a_slot(slot_id="a" * 32)
        early_b = self.a_slot(taken_at=self.MOMENT - timedelta(minutes=1), slot_id="b" * 32)
        early_c = self.a_slot(taken_at=self.MOMENT - timedelta(minutes=1), slot_id="c" * 32)
        for slot in (late, early_c, early_b):
            ledger.add_slot(slot)
        try:
            assert ledger.live_slots() == [early_b, early_c, late]
        finally:
            for slot in (late, early_c, early_b):
                ledger.remove_slot(f"{slot.slot_id}")

    def test_removing_a_slot_is_true_once_and_false_after(self, tmp_path: Path) -> None:
        ledger = ThrottleLedger(tmp_path)
        slot = self.a_slot()
        ledger.add_slot(slot)

        assert ledger.remove_slot(f"{slot.slot_id}") is True
        assert ledger.remove_slot(f"{slot.slot_id}") is False
        assert ledger.live_slots() == []
        assert not (tmp_path / "slots" / f"{slot.slot_id}.json").exists()
        assert not (tmp_path / "slots" / f"{slot.slot_id}.lock").exists()

    def test_a_slot_without_an_id_is_refused(self, tmp_path: Path) -> None:
        slot = ThrottleSlot(slot_id=None, repository="repository", task="K01", taken_at=self.MOMENT)
        with pytest.raises(SEThrottleFolderError):
            ThrottleLedger(tmp_path).add_slot(slot)

    def test_a_slot_that_cannot_be_written_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "throttle"
        folder.write_text("a file, not a folder", encoding="utf-8")
        with pytest.raises(SEThrottleFolderError):
            ThrottleLedger(folder).add_slot(self.a_slot())

    def test_a_corrupt_slot_file_is_refused(self, tmp_path: Path) -> None:
        slot_id = uuid4().hex
        holder = FileLock(tmp_path / "slots" / f"{slot_id}.lock")
        assert holder.try_acquire()
        try:
            (tmp_path / "slots" / f"{slot_id}.json").write_text("{not json", encoding="utf-8")
            with pytest.raises(SEThrottleFolderError):
                ThrottleLedger(tmp_path).live_slots()
        finally:
            holder.release()

    def test_the_slot_of_a_killed_process_is_dropped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        ledger = ThrottleLedger(tmp_path)
        child = self.a_child(self.HOLD_A_SLOT, tmp_path)
        try:
            slots = ledger.live_slots()
            assert [slot.repository for slot in slots] == ["child"]
            with caplog.at_level(logging.WARNING):
                self.end(child)
                assert self.comes_true_within_a_second(lambda: ledger.live_slots() == [])
            assert [record for record in caplog.records if record.levelno == logging.WARNING]
            assert not (tmp_path / "slots" / f"{slots[0].slot_id}.json").exists()
        finally:
            self.end(child)

    def test_there_are_no_starts_before_the_first_one(self, tmp_path: Path) -> None:
        assert ThrottleLedger(tmp_path).starts(self.MOMENT) == []

    def test_starts_keeps_only_those_after_since_and_sorts_them(self, tmp_path: Path) -> None:
        ledger = ThrottleLedger(tmp_path)
        later = self.MOMENT + timedelta(seconds=60)
        middle = self.MOMENT + timedelta(seconds=30)
        for moment in (later, self.MOMENT, middle):
            ledger.add_start(moment)

        assert ThrottleLedger(tmp_path).starts(self.MOMENT) == [middle, later]

    def test_starts_prunes_the_older_ones(self, tmp_path: Path) -> None:
        ledger = ThrottleLedger(tmp_path)
        later = self.MOMENT + timedelta(seconds=60)
        ledger.add_start(self.MOMENT)
        ledger.add_start(later)

        ledger.starts(self.MOMENT + timedelta(seconds=30))

        assert ledger.starts(self.MOMENT - timedelta(hours=1)) == [later]

    def test_registered_settings_are_live_for_another_ledger(self, tmp_path: Path) -> None:
        first = OrchestratorThrottleConfig.model_validate({"max-running": 3})
        second = OrchestratorThrottleConfig.model_validate({"max-running": 5})
        one = ThrottleLedger(tmp_path)
        two = ThrottleLedger(tmp_path)
        one.register("first", first)
        two.register("second", second)

        live = ThrottleLedger(tmp_path).live_settings()

        assert sorted(config.max_running for config in live) == [3, 5]
        assert first in live
        assert second in live

    def test_the_settings_of_an_ended_process_are_dropped(self, tmp_path: Path) -> None:
        ledger = ThrottleLedger(tmp_path)
        child = self.a_child(self.REGISTER, tmp_path)
        try:
            assert [config.max_running for config in ledger.live_settings()] == [2]
            self.end(child)
            assert self.comes_true_within_a_second(lambda: ledger.live_settings() == [])
        finally:
            self.end(child)
