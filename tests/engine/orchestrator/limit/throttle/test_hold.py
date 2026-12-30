from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, List, Optional

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait


class TestMachineThrottleHold:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)

    def a_config(
        self, running: int, starts: int, window_s: int, hold_s: int, wait_s: int
    ) -> OrchestratorThrottleConfig:
        return OrchestratorThrottleConfig.model_validate(
            {
                "max-running": running,
                "max-starts-per-minute": starts,
                "start-window-s": window_s,
                "max-hold-s": hold_s,
                "wait-limit-s": wait_s,
            }
        )

    def a_credit(self, tmp_path: Path, moment: List[datetime]) -> CreditCheck:
        return CreditCheck(CreditPolicy(), folder=tmp_path / "credits", clock=lambda: moment[0])

    def a_throttle(
        self,
        tmp_path: Path,
        repository: str,
        moment: List[datetime],
        config: Optional[OrchestratorThrottleConfig],
    ) -> MachineThrottle:
        return MachineThrottle(
            config,
            repository,
            credit=self.a_credit(tmp_path, moment),
            folder=tmp_path / "throttle",
            clock=lambda: moment[0],
        )

    def test_the_stricter_settings_of_the_repositories_apply_to_each(self, tmp_path: Path) -> None:
        moment = [self.START]
        throttles = [
            self.a_throttle(tmp_path, "first", moment, self.a_config(3, 3, 60, 100, 10)),
            self.a_throttle(tmp_path, "second", moment, self.a_config(0, 0, 120, 300, 30)),
            self.a_throttle(tmp_path, "third", moment, self.a_config(5, 5, 30, 200, 20)),
        ]
        for throttle in throttles:
            throttle.settings()

        settings = [throttle.settings() for throttle in throttles]

        assert settings == [self.a_config(3, 3, 120, 300, 30)] * 3

    def test_a_rate_limit_of_one_repository_holds_the_other(self, tmp_path: Path) -> None:
        moment = [self.START]
        config = self.a_config(10, 10, 60, 7200, 1500)
        second = self.a_throttle(tmp_path, "second", moment, config)
        hold = self.a_credit(tmp_path, moment).report_rate_limit("anthropic", 120, task="T1")

        wait = second.try_take("K01", "anthropic")

        assert isinstance(wait, ThrottleWait)
        assert wait.reason == ThrottleWaitReason.RATE_LIMITED
        assert wait.until == hold.until
        moment[0] = hold.until + timedelta(seconds=1)
        assert isinstance(second.try_take("K01", "anthropic"), ThrottleSlot)

    def test_a_report_during_the_hold_does_not_lengthen_it(self, tmp_path: Path) -> None:
        moment = [self.START]
        second = self.a_throttle(tmp_path, "second", moment, self.a_config(10, 10, 60, 7200, 1500))
        credit = self.a_credit(tmp_path, moment)
        hold = credit.report_rate_limit("anthropic", 120, task="T1")
        moment[0] = self.START + timedelta(seconds=60)
        credit.report_rate_limit("anthropic", 600, task="T2")

        wait = second.try_take("K01", "anthropic")

        assert isinstance(wait, ThrottleWait)
        assert wait.until == hold.until

    def test_without_settings_the_hold_still_applies_and_nothing_is_written(self, tmp_path: Path) -> None:
        moment = [self.START]
        throttle = self.a_throttle(tmp_path, "first", moment, None)
        self.a_credit(tmp_path, moment).report_rate_limit("anthropic", 120, task="T1")

        wait = throttle.try_take("K01", "anthropic")
        slot = throttle.try_take("K02")

        assert throttle.settings() is None
        assert isinstance(wait, ThrottleWait)
        assert wait.reason == ThrottleWaitReason.RATE_LIMITED
        assert isinstance(slot, ThrottleSlot)
        assert slot.slot_id is None
        assert slot.forced is False
        assert not (tmp_path / "throttle").exists()

    def test_the_state_tells_the_figures_the_hold_and_the_waits(self, tmp_path: Path) -> None:
        moment = [self.START]
        config = self.a_config(10, 10, 60, 7200, 1500)
        first = self.a_throttle(tmp_path, "first", moment, config)
        second = self.a_throttle(tmp_path, "second", moment, config)
        first.try_take("K01")
        hold = self.a_credit(tmp_path, moment).report_rate_limit("anthropic", 120, task="T1")
        wait = second.try_take("K02", "anthropic")
        assert isinstance(wait, ThrottleWait)

        state = second.state()

        assert (state.running, state.max_running, state.starts, state.max_starts, state.window_s) == (1, 10, 1, 10, 60)
        assert state.hold_until == hold.until
        assert state.hold_met_by == "T1"
        assert state.waits == [wait]
        assert state.lines() == [
            "Agents running: 1 of 10. Starts in the last 60 s: 1 of 10.",
            "Held until 12:02:00 UTC after a rate limit met by T1.",
            wait.summary,
        ]
