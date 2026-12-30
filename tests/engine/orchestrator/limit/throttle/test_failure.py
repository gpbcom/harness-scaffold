from __future__ import annotations

import asyncio
import logging
import time
from pathlib import Path

import pytest

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot


class TestMachineThrottleFailure:
    def a_throttle(self, folder: Path, credits_folder: Path, wait_limit_s: int) -> MachineThrottle:
        config = OrchestratorThrottleConfig.model_validate(
            {"max-running": 1, "max-starts-per-minute": 0, "wait-limit-s": wait_limit_s}
        )
        credit = CreditCheck(CreditPolicy(), folder=credits_folder)
        return MachineThrottle(config, "first", credit=credit, folder=folder, poll_interval_s=0.05)

    def test_an_agent_waiting_past_the_limit_starts_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        throttle = self.a_throttle(tmp_path / "throttle", tmp_path / "credits", 1)
        assert isinstance(throttle.try_take("K01"), ThrottleSlot)
        asked = time.monotonic()

        slot = asyncio.run(asyncio.wait_for(throttle.take("K02"), 10))

        assert time.monotonic() - asked >= 1
        assert slot.forced is True
        assert slot.slot_id is None
        assert slot.warning is not None
        assert "K02" in slot.warning
        assert slot.warning in throttle.state().warnings
        assert any(record.levelno == logging.WARNING and "K02" in record.getMessage() for record in caplog.records)

    def test_an_agent_starts_at_once_when_the_throttle_itself_fails(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        folder = tmp_path / "throttle"
        folder.write_text("not a folder", encoding="utf-8")
        throttle = self.a_throttle(folder, tmp_path / "credits", 1500)

        slot = asyncio.run(asyncio.wait_for(throttle.take("K01"), 10))

        assert slot.forced is True
        assert slot.slot_id is None
        assert slot.warning is not None
        assert "K01" in slot.warning
        assert throttle.warnings == [slot.warning]
        assert any(record.levelno == logging.WARNING and "K01" in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize("name", ["stop", "kill", "cancel"])
    def test_the_throttle_cannot_stop_a_running_agent(self, name: str) -> None:
        assert not hasattr(MachineThrottle, name)
