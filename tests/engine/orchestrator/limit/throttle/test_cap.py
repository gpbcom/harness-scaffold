from __future__ import annotations

import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, List

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.ledger.ledger import ThrottleLedger
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait


class TestMachineThrottleCap:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)
    STAND_IN_SESSION: ClassVar[str] = """\
import sys
from pathlib import Path
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot

config = OrchestratorThrottleConfig.model_validate(
    {"max-running": int(sys.argv[4]), "max-starts-per-minute": 0}
)
credit = CreditCheck(CreditPolicy(), folder=Path(sys.argv[2]))
throttle = MachineThrottle(config, sys.argv[3], credit=credit, folder=Path(sys.argv[1]))
print("ready", flush=True)
sys.stdin.readline()
taken = [throttle.try_take(f"K0{number}") for number in range(int(sys.argv[5]))]
print(sum(isinstance(outcome, ThrottleSlot) for outcome in taken), flush=True)
sys.stdin.readline()
"""

    def a_throttle(
        self, tmp_path: Path, repository: str, moment: List[datetime], max_running: int, max_hold_s: int = 7200
    ) -> MachineThrottle:
        config = OrchestratorThrottleConfig.model_validate(
            {"max-running": max_running, "max-starts-per-minute": 0, "max-hold-s": max_hold_s}
        )
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits", clock=lambda: moment[0])
        return MachineThrottle(config, repository, credit=credit, folder=tmp_path / "throttle", clock=lambda: moment[0])

    def a_session(self, tmp_path: Path, repository: str, max_running: int, asked: int) -> subprocess.Popen[str]:
        return subprocess.Popen(
            [
                sys.executable,
                "-c",
                self.STAND_IN_SESSION,
                str(tmp_path / "throttle"),
                str(tmp_path / "credits"),
                str(tmp_path / repository),
                str(max_running),
                str(asked),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )

    def answer(self, session: subprocess.Popen[str]) -> str:
        assert session.stdout is not None
        return session.stdout.readline().strip()

    def tell(self, session: subprocess.Popen[str]) -> None:
        assert session.stdin is not None
        session.stdin.write("go\n")
        session.stdin.flush()

    def end(self, session: subprocess.Popen[str]) -> None:
        session.kill()
        session.communicate()

    def test_the_agent_above_the_cap_waits_until_one_is_given_back(self, tmp_path: Path) -> None:
        moment = [self.START]
        first = self.a_throttle(tmp_path, "first", moment, 2)
        second = self.a_throttle(tmp_path, "second", moment, 2)
        held = first.try_take("K01")
        assert isinstance(held, ThrottleSlot)
        assert held.slot_id is not None
        assert isinstance(second.try_take("K02"), ThrottleSlot)

        wait = second.try_take("K03")

        assert isinstance(wait, ThrottleWait)
        assert wait.reason == ThrottleWaitReason.RUNNING_FULL
        assert wait.since == self.START
        first.give_back(held)
        assert isinstance(second.try_take("K03"), ThrottleSlot)
        assert second.waiting == []

    def test_a_waiting_task_keeps_the_time_it_first_waited(self, tmp_path: Path) -> None:
        moment = [self.START]
        throttle = self.a_throttle(tmp_path, "first", moment, 1)
        throttle.try_take("K01")
        throttle.try_take("K02")
        moment[0] = self.START + timedelta(seconds=30)

        wait = throttle.try_take("K02")

        assert isinstance(wait, ThrottleWait)
        assert wait.since == self.START
        assert throttle.waiting == [wait]

    def test_two_sessions_never_run_more_agents_than_the_cap(self, tmp_path: Path) -> None:
        sessions = [self.a_session(tmp_path, name, 2, 3) for name in ("first", "second")]
        try:
            assert [self.answer(session) for session in sessions] == ["ready", "ready"]
            for session in sessions:
                self.tell(session)
            held = [int(self.answer(session)) for session in sessions]
            ledger = ThrottleLedger(tmp_path / "throttle")
            ledger.lock()
            try:
                live = ledger.live_slots()
            finally:
                ledger.unlock()

            assert sum(held) == 2
            assert len(live) == 2
        finally:
            for session in sessions:
                self.end(session)

    def test_the_slot_of_a_killed_holder_is_free_within_one_second(self, tmp_path: Path) -> None:
        throttle = self.a_throttle(tmp_path, "second", [datetime.now(UTC)], 1)
        holder = self.a_session(tmp_path, "first", 1, 1)
        try:
            assert self.answer(holder) == "ready"
            self.tell(holder)
            assert self.answer(holder) == "1"
            assert isinstance(throttle.try_take("K02"), ThrottleWait)

            holder.kill()
            holder.wait()
            deadline = time.monotonic() + 1.0
            outcome = throttle.try_take("K02")
            while isinstance(outcome, ThrottleWait) and time.monotonic() < deadline:
                time.sleep(0.05)
                outcome = throttle.try_take("K02")

            assert isinstance(outcome, ThrottleSlot)
            assert outcome.slot_id is not None
        finally:
            self.end(holder)

    def test_a_slot_held_longer_than_the_longest_hold_is_not_counted(self, tmp_path: Path) -> None:
        moment = [self.START]
        first = self.a_throttle(tmp_path, "first", moment, 1, max_hold_s=100)
        second = self.a_throttle(tmp_path, "second", moment, 1, max_hold_s=100)
        first.try_take("K01")
        assert isinstance(second.try_take("K02"), ThrottleWait)
        moment[0] = self.START + timedelta(seconds=101)

        outcome = second.try_take("K02")

        assert isinstance(outcome, ThrottleSlot)
        assert second.state().running == 1
