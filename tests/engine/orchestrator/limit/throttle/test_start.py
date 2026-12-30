from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, List

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait


class TestMachineThrottleStart:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)

    def a_throttle(self, tmp_path: Path, repository: str, moment: List[datetime]) -> MachineThrottle:
        config = OrchestratorThrottleConfig.model_validate(
            {"max-running": 0, "max-starts-per-minute": 2, "start-window-s": 60}
        )
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits", clock=lambda: moment[0])
        return MachineThrottle(config, repository, credit=credit, folder=tmp_path / "throttle", clock=lambda: moment[0])

    def start_and_give_back(self, throttle: MachineThrottle, task: str) -> None:
        slot = throttle.try_take(task)
        assert isinstance(slot, ThrottleSlot)
        throttle.give_back(slot)

    def test_a_start_given_back_still_counts_in_the_window(self, tmp_path: Path) -> None:
        moment = [self.START]
        throttle = self.a_throttle(tmp_path, "first", moment)
        self.start_and_give_back(throttle, "K01")
        self.start_and_give_back(throttle, "K02")

        wait = throttle.try_take("K03")

        assert isinstance(wait, ThrottleWait)
        assert wait.reason == ThrottleWaitReason.STARTS_SPENT
        assert throttle.state().running == 0
        assert throttle.state().starts == 2

    def test_two_repositories_share_the_cap_and_the_window(self, tmp_path: Path) -> None:
        moment = [self.START]
        first = self.a_throttle(tmp_path, "first", moment)
        second = self.a_throttle(tmp_path, "second", moment)
        self.start_and_give_back(first, "K01")
        self.start_and_give_back(second, "K02")

        waits = [first.try_take("K03"), second.try_take("K04")]

        assert [wait.reason for wait in waits if isinstance(wait, ThrottleWait)] == [
            ThrottleWaitReason.STARTS_SPENT,
            ThrottleWaitReason.STARTS_SPENT,
        ]

    def test_the_next_agent_starts_once_the_window_has_passed(self, tmp_path: Path) -> None:
        moment = [self.START]
        throttle = self.a_throttle(tmp_path, "first", moment)
        self.start_and_give_back(throttle, "K01")
        self.start_and_give_back(throttle, "K02")
        moment[0] = self.START + timedelta(seconds=59)
        assert isinstance(throttle.try_take("K03"), ThrottleWait)
        moment[0] = self.START + timedelta(seconds=61)

        outcome = throttle.try_take("K03")

        assert isinstance(outcome, ThrottleSlot)
        assert outcome.taken_at == moment[0]
        assert throttle.waiting == []
        assert throttle.state().starts == 1
