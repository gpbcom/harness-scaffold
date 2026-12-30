from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, List, Optional

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.ledger.ledger import ThrottleLedger
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal


class TestMachineThrottleRelease:
    DIGEST: ClassVar[str] = "sha256:" + "0" * 64
    STARTED: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)

    def a_throttle(self, tmp_path: Path, repository: str, run: Optional[str] = None) -> MachineThrottle:
        config = OrchestratorThrottleConfig.model_validate({"max-running": 10, "max-starts-per-minute": 0})
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        return MachineThrottle(config, repository, run=run, credit=credit, folder=tmp_path / "throttle")

    def a_slot(self, throttle: MachineThrottle, task: str) -> ThrottleSlot:
        slot = throttle.try_take(task)
        assert isinstance(slot, ThrottleSlot)
        assert slot.slot_id is not None
        return slot

    def a_journal(self) -> RunJournal:
        tasks = [
            {"id": "K02", "digest": self.DIGEST, "state": "running", "started": self.STARTED},
            {"id": "K01", "digest": self.DIGEST, "state": "running", "started": self.STARTED},
            {"id": "K03", "digest": self.DIGEST},
        ]
        return RunJournal.model_validate(
            {"ticket": "T1.01", "plan-digest": self.DIGEST, "own-files": ["a.py"], "tasks": tasks}
        )

    def live_ids(self, tmp_path: Path) -> List[Optional[str]]:
        ledger = ThrottleLedger(tmp_path / "throttle")
        ledger.lock()
        try:
            live = ledger.live_slots()
        finally:
            ledger.unlock()
        return sorted((slot.slot_id for slot in live), key=str)

    def test_a_slot_given_back_twice_frees_only_itself(self, tmp_path: Path) -> None:
        throttle = self.a_throttle(tmp_path, "first")
        given = self.a_slot(throttle, "K01")
        kept = self.a_slot(throttle, "K02")

        throttle.give_back(given)
        throttle.give_back(given)

        assert self.live_ids(tmp_path) == [kept.slot_id]

    def test_a_stopped_run_gives_back_the_slots_of_its_running_tasks_only(self, tmp_path: Path) -> None:
        run = self.a_throttle(tmp_path, "first", "T1.01")
        other_run = self.a_throttle(tmp_path, "first", "T1.02")
        other_repository = self.a_throttle(tmp_path, "second", "T1.01")
        self.a_slot(run, "K01")
        self.a_slot(run, "K02")
        kept = [
            self.a_slot(run, "K03"),
            self.a_slot(other_run, "K01"),
            self.a_slot(other_repository, "K01"),
        ]
        recorder = self.a_throttle(tmp_path, "first", "T1.01")

        given = recorder.give_back_run(self.a_journal())

        assert given == ["K01", "K02"]
        assert self.live_ids(tmp_path) == sorted((slot.slot_id for slot in kept), key=str)

    def test_a_stop_recorded_again_gives_back_nothing(self, tmp_path: Path) -> None:
        run = self.a_throttle(tmp_path, "first", "T1.01")
        self.a_slot(run, "K01")
        run.give_back_run(self.a_journal())

        assert run.give_back_run(self.a_journal()) == []
