from __future__ import annotations

import asyncio
import logging
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, List, Optional

import pytest

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind


class TestWait:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)
    TICKET: ClassVar[str] = "T9.99"
    PROVIDER: ClassVar[str] = "anthropic"

    def a_recorder(self, tmp_path: Path, begun: bool = True) -> JournalRecorder:
        git_dir = tmp_path / "repository" / ".git"
        git_dir.mkdir(parents=True)
        recorder = JournalRecorder(git_dir, self.TICKET)
        if begun:
            recorder.begin(["src/a.py"], [{"id": "K01", "title": "One", "brief": "Build K01."}])
        return recorder

    def a_credit(self, tmp_path: Path, moment: List[datetime]) -> CreditCheck:
        return CreditCheck(CreditPolicy(), folder=tmp_path / "credits", clock=lambda: moment[0])

    def a_throttle(
        self,
        tmp_path: Path,
        moment: List[datetime],
        recorder: Optional[JournalRecorder],
        max_running: int = 1,
        max_starts: int = 0,
        wait_limit_s: int = 1500,
        folder: Optional[Path] = None,
    ) -> MachineThrottle:
        config = OrchestratorThrottleConfig.model_validate(
            {
                "max-running": max_running,
                "max-starts-per-minute": max_starts,
                "start-window-s": 60,
                "wait-limit-s": wait_limit_s,
            }
        )
        return MachineThrottle(
            config,
            "first",
            run=self.TICKET,
            credit=self.a_credit(tmp_path, moment),
            folder=folder if folder is not None else tmp_path / "throttle",
            clock=lambda: moment[0],
            poll_interval_s=0.01,
            recorder=recorder,
        )

    def a_held_slot(self, throttle: MachineThrottle) -> ThrottleSlot:
        held = throttle.try_take("K00")
        assert isinstance(held, ThrottleSlot)
        return held

    def assert_the_wait_is_kept(
        self, recorder: JournalRecorder, slot: ThrottleSlot, reason: ThrottleWaitReason, elapsed_s: float
    ) -> None:
        assert 0 < slot.waited_s <= elapsed_s
        assert slot.wait_reason == reason
        events = recorder.events()
        assert len(events) == 1
        assert events[0].kind == JournalEventKind.THROTTLE_WAIT
        assert events[0].task == "K01"
        assert events[0].reason == reason.value
        assert events[0].waited_s == slot.waited_s

    def test_a_wait_for_a_running_slot_is_kept_in_the_journal(self, tmp_path: Path) -> None:
        recorder = self.a_recorder(tmp_path)
        throttle = self.a_throttle(tmp_path, [self.START], recorder)
        held = self.a_held_slot(throttle)
        asked = time.monotonic()

        slot = asyncio.run(self.take_after(throttle, lambda: throttle.give_back(held)))

        assert slot.forced is False
        assert slot.slot_id is not None
        self.assert_the_wait_is_kept(recorder, slot, ThrottleWaitReason.RUNNING_FULL, time.monotonic() - asked)

    def test_a_wait_for_a_start_of_the_minute_is_kept_in_the_journal(self, tmp_path: Path) -> None:
        moment = [self.START]
        recorder = self.a_recorder(tmp_path)
        throttle = self.a_throttle(tmp_path, moment, recorder, max_running=0, max_starts=1)
        self.a_held_slot(throttle)
        asked = time.monotonic()

        def lift() -> None:
            moment[0] = self.START + timedelta(seconds=61)

        slot = asyncio.run(self.take_after(throttle, lift))

        assert slot.forced is False
        self.assert_the_wait_is_kept(recorder, slot, ThrottleWaitReason.STARTS_SPENT, time.monotonic() - asked)

    def test_a_wait_for_a_rate_limit_hold_is_kept_in_the_journal(self, tmp_path: Path) -> None:
        moment = [self.START]
        recorder = self.a_recorder(tmp_path)
        throttle = self.a_throttle(tmp_path, moment, recorder, max_running=10)
        hold = self.a_credit(tmp_path, moment).report_rate_limit(self.PROVIDER, 120, task="T1")
        asked = time.monotonic()

        def lift() -> None:
            moment[0] = hold.until + timedelta(seconds=1)

        slot = asyncio.run(self.take_after(throttle, lift, self.PROVIDER))

        assert slot.forced is False
        self.assert_the_wait_is_kept(recorder, slot, ThrottleWaitReason.RATE_LIMITED, time.monotonic() - asked)

    def test_a_start_forced_past_the_wait_limit_is_kept_in_the_journal(self, tmp_path: Path) -> None:
        recorder = self.a_recorder(tmp_path)
        throttle = self.a_throttle(tmp_path, [self.START], recorder, wait_limit_s=1)
        self.a_held_slot(throttle)
        asked = time.monotonic()

        slot = asyncio.run(asyncio.wait_for(throttle.take("K01"), 10))

        assert slot.forced is True
        assert slot.slot_id is None
        assert slot.waited_s >= 1
        self.assert_the_wait_is_kept(recorder, slot, ThrottleWaitReason.RUNNING_FULL, time.monotonic() - asked)

    def test_the_reason_kept_is_that_of_the_last_wait(self, tmp_path: Path) -> None:
        moment = [self.START]
        recorder = self.a_recorder(tmp_path)
        throttle = self.a_throttle(tmp_path, moment, recorder)
        held = self.a_held_slot(throttle)
        hold = self.a_credit(tmp_path, moment).report_rate_limit(self.PROVIDER, 120, task="T1")

        async def scenario() -> ThrottleSlot:
            def lift_the_hold() -> None:
                moment[0] = hold.until + timedelta(seconds=1)

            async def give_back_once_full() -> None:
                while [wait.reason for wait in throttle.waiting] != [ThrottleWaitReason.RUNNING_FULL]:
                    await asyncio.sleep(0.01)
                throttle.give_back(held)

            giving = asyncio.create_task(give_back_once_full())
            slot = await self.take_after(throttle, lift_the_hold, self.PROVIDER)
            await giving
            return slot

        asked = time.monotonic()

        slot = asyncio.run(asyncio.wait_for(scenario(), 10))

        self.assert_the_wait_is_kept(recorder, slot, ThrottleWaitReason.RUNNING_FULL, time.monotonic() - asked)

    def test_an_agent_let_through_at_once_writes_no_event(self, tmp_path: Path) -> None:
        recorder = self.a_recorder(tmp_path)
        throttle = self.a_throttle(tmp_path, [self.START], recorder)
        before = recorder.location().read_bytes()

        slot = asyncio.run(throttle.take("K01"))

        assert slot.forced is False
        assert slot.waited_s == 0.0
        assert slot.wait_reason is None
        assert recorder.events() == []
        assert recorder.location().read_bytes() == before

    def test_an_agent_forced_without_waiting_writes_no_event(self, tmp_path: Path) -> None:
        recorder = self.a_recorder(tmp_path)
        folder = tmp_path / "not-a-folder"
        folder.write_text("not a folder", encoding="utf-8")
        throttle = self.a_throttle(tmp_path, [self.START], recorder, folder=folder)

        slot = asyncio.run(throttle.take("K01"))

        assert slot.forced is True
        assert slot.waited_s == 0.0
        assert slot.wait_reason is None
        assert recorder.events() == []

    @pytest.mark.parametrize("failure", ["missing", "unreadable", "unwritable"])
    def test_a_journal_that_fails_never_stops_the_agent(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, failure: str
    ) -> None:
        recorder = self.a_recorder(tmp_path, begun=failure != "missing")
        match failure:
            case "unreadable":
                recorder.location().write_text("not JSON", encoding="utf-8")
            case "unwritable":
                name = f"{JournalRecorder.TEMPORARY_PREFIX}stuck{JournalRecorder.TEMPORARY_SUFFIX}"
                (recorder.location().parent / name).mkdir()
        before = recorder.location().read_bytes() if recorder.exists() else None
        throttle = self.a_throttle(tmp_path, [self.START], recorder)
        held = self.a_held_slot(throttle)

        slot = asyncio.run(self.take_after(throttle, lambda: throttle.give_back(held)))

        assert slot.forced is False
        assert slot.slot_id is not None
        assert slot.warning is None
        assert slot.waited_s > 0
        assert slot.wait_reason == ThrottleWaitReason.RUNNING_FULL
        assert (recorder.location().read_bytes() if recorder.exists() else None) == before
        assert any(
            record.levelno == logging.WARNING and record.name == MachineThrottle.__module__ for record in caplog.records
        )

    def test_without_a_recorder_nothing_is_written(self, tmp_path: Path) -> None:
        recorder = self.a_recorder(tmp_path)
        before = recorder.location().read_bytes()
        throttle = self.a_throttle(tmp_path, [self.START], None)
        held = self.a_held_slot(throttle)

        slot = asyncio.run(self.take_after(throttle, lambda: throttle.give_back(held)))

        assert slot.waited_s > 0
        assert slot.wait_reason == ThrottleWaitReason.RUNNING_FULL
        assert recorder.location().read_bytes() == before

    async def take_after(
        self, throttle: MachineThrottle, lift: Callable[[], None], provider: Optional[str] = None
    ) -> ThrottleSlot:
        taking = asyncio.create_task(throttle.take("K01", provider))
        while not throttle.waiting and not taking.done():
            await asyncio.sleep(0.01)
        await asyncio.sleep(0.05)
        lift()
        return await asyncio.wait_for(taking, 10)
