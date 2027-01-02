from __future__ import annotations

# Standard library imports
import asyncio
import itertools
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from tests.module.ticket.done.check.gate.helpers import a_step, a_tree


class TestTime:
    START: ClassVar[datetime] = datetime(2027, 1, 2, 12, 0, 0, tzinfo=UTC)
    TICK_S: ClassVar[int] = 5

    def _at(self, tick: int) -> datetime:
        return self.START + timedelta(seconds=self.TICK_S * tick)

    def _clock(self) -> Callable[[], datetime]:
        """Give a clock that starts at ``START`` and moves ``TICK_S`` seconds at each reading."""
        ticks = itertools.count()
        return lambda: self._at(next(ticks))

    def _slot(self, root: Path) -> HeavySlot:
        return HeavySlot(root / "slots", slots=1, poll_interval_s=0.01, environment={})

    def _gate(
        self,
        root: Path,
        steps: Sequence[DoneStep],
        clock: Optional[Callable[[], datetime]] = None,
        slot: Optional[HeavySlot] = None,
        lock: Optional[EndToEndLock] = None,
        timeout_s: int = 60,
    ) -> DoneGate:
        return DoneGate(
            steps=steps,
            tree=a_tree(root),
            evidence=EvidenceFile(root / "evidence"),
            slot=slot if slot is not None else self._slot(root),
            timeout_s=timeout_s,
            lock=lock,
            clock=clock,
        )

    def test_every_verdict_has_its_times_and_its_slot_wait(self, tmp_path: Path) -> None:
        steps = [
            a_step("lint", "pass"),
            a_step("types", "import sys; sys.exit(1)"),
            a_step("docs", "pass", folder="absent"),
            a_step("test", "pass", heavy=True),
        ]
        gate = self._gate(tmp_path, steps)
        asyncio.run(gate.execute())
        assert len(gate.verdicts) == 4
        for verdict in gate.verdicts:
            assert verdict.started is not None
            assert verdict.ended is not None
            assert verdict.started.utcoffset() == timedelta(0)
            assert verdict.duration_s == (verdict.ended - verdict.started).total_seconds()
            assert verdict.duration_s >= 0
            assert verdict.slot_wait_s >= 0.0

    def test_the_default_clock_gives_the_present_time(self, tmp_path: Path) -> None:
        gate = self._gate(tmp_path, [a_step("lint", "pass")])
        before = datetime.now(UTC)
        asyncio.run(gate.execute())
        after = datetime.now(UTC)
        verdict = gate.verdicts[0]
        assert verdict.started is not None
        assert verdict.ended is not None
        assert before <= verdict.started <= verdict.ended <= after

    def test_the_times_and_the_duration_come_from_the_clock(self, tmp_path: Path) -> None:
        clock = self._clock()
        gate = self._gate(tmp_path, [a_step("lint", "pass"), a_step("test", "pass")], clock=clock)
        assert gate.clock is clock
        asyncio.run(gate.execute())
        assert [(v.started, v.ended, v.duration_s) for v in gate.verdicts] == [
            (self._at(0), self._at(1), float(self.TICK_S)),
            (self._at(2), self._at(3), float(self.TICK_S)),
        ]

    def test_the_clock_is_read_just_before_and_just_after_the_command(self, tmp_path: Path) -> None:
        marker = tmp_path / "marker.txt"
        seen: List[bool] = []

        def clock() -> datetime:
            seen.append(marker.exists())
            return self.START

        gate = self._gate(tmp_path, [a_step("lint", f"open({str(marker)!r}, 'w').close()")], clock=clock)
        asyncio.run(gate.execute())
        assert seen == [False, True]

    def test_the_first_heavy_step_carries_the_wait_of_initialize(self, tmp_path: Path) -> None:
        holder = self._slot(tmp_path)
        slot = self._slot(tmp_path)
        steps = [a_step("lint", "pass"), a_step("test", "pass", heavy=True), a_step("build", "pass", heavy=True)]
        gate = self._gate(tmp_path, steps, slot=slot)
        assert gate.slot_wait_s == 0.0

        async def scenario() -> None:
            async def release_later() -> None:
                await asyncio.sleep(0.3)
                holder.release()

            releaser = asyncio.create_task(release_later())
            await asyncio.wait_for(gate.execute(), 60)
            await releaser

        assert holder.try_take()
        try:
            asyncio.run(scenario())
        finally:
            holder.release()
        assert gate.slot_wait_s >= 0.2
        assert gate.slot_wait_s == slot.waited_s
        assert [verdict.slot_wait_s for verdict in gate.verdicts] == [0.0, gate.slot_wait_s, 0.0]

    def test_a_not_applicable_heavy_step_leaves_the_wait_to_the_first_one_run(self, tmp_path: Path) -> None:
        holder = self._slot(tmp_path)
        steps = [a_step("docs", "pass", folder="absent", heavy=True), a_step("test", "pass", heavy=True)]
        gate = self._gate(tmp_path, steps)

        async def scenario() -> None:
            async def release_later() -> None:
                await asyncio.sleep(0.3)
                holder.release()

            releaser = asyncio.create_task(release_later())
            await asyncio.wait_for(gate.execute(), 60)
            await releaser

        assert holder.try_take()
        try:
            asyncio.run(scenario())
        finally:
            holder.release()
        assert gate.slot_wait_s >= 0.2
        assert [verdict.slot_wait_s for verdict in gate.verdicts] == [0.0, gate.slot_wait_s]

    def test_a_gate_with_no_heavy_step_has_waited_for_no_slot(self, tmp_path: Path) -> None:
        gate = self._gate(tmp_path, [a_step("lint", "pass")])
        asyncio.run(gate.execute())
        assert gate.slot_wait_s == 0.0
        assert gate.verdicts[0].slot_wait_s == 0.0

    def test_an_end_to_end_step_adds_the_wait_for_its_lock_and_starts_after_it(self, tmp_path: Path) -> None:
        holder = self._slot(tmp_path)
        slot = self._slot(tmp_path)
        lock = EndToEndLock(tmp_path / "slots", poll_interval_s=0.01)
        other = EndToEndLock(tmp_path / "slots")
        held_at_reading: List[bool] = []

        def clock() -> datetime:
            held_at_reading.append(lock.held)
            return self.START

        gate = self._gate(tmp_path, [a_step("e2e", "pass", heavy=True)], clock=clock, slot=slot, lock=lock)

        async def scenario() -> None:
            running = asyncio.create_task(gate.execute())
            await asyncio.sleep(0.3)
            holder.release()
            while not slot.held:
                await asyncio.sleep(0.01)
            await asyncio.sleep(0.3)
            other.release()
            await asyncio.wait_for(running, 60)

        assert holder.try_take()
        assert other.try_take()
        try:
            asyncio.run(asyncio.wait_for(scenario(), 90))
        finally:
            holder.release()
            other.release()
        assert gate.slot_wait_s >= 0.2
        assert gate.verdicts[0].slot_wait_s >= gate.slot_wait_s + 0.2
        assert held_at_reading == [True, True]

    def test_a_not_applicable_step_takes_no_time(self, tmp_path: Path) -> None:
        steps = [
            a_step("install", "import sys; sys.exit(1)"),
            a_step("lint", "pass"),
            a_step("docs", "pass", pack="node", folder="absent", heavy=True),
        ]
        gate = self._gate(tmp_path, steps, clock=self._clock())
        asyncio.run(gate.execute())
        skipped = gate.verdicts[1:]
        assert [verdict.status for verdict in skipped] == [DoneStatus.NOT_APPLICABLE] * 2
        assert [(v.started, v.ended, v.duration_s, v.slot_wait_s) for v in skipped] == [
            (self._at(2), self._at(2), 0.0, 0.0),
            (self._at(3), self._at(3), 0.0, 0.0),
        ]

    def test_a_timed_out_step_has_its_times(self, tmp_path: Path) -> None:
        step = a_step("test", "import time; time.sleep(30)")
        gate = self._gate(tmp_path, [step], clock=self._clock(), timeout_s=1)
        asyncio.run(gate.execute())
        verdict = gate.verdicts[0]
        assert verdict.status == DoneStatus.FAILED
        assert verdict.exit_code is None
        assert (verdict.started, verdict.ended, verdict.duration_s) == (self._at(0), self._at(1), float(self.TICK_S))
        assert verdict.slot_wait_s == 0.0

    def test_timing_changes_no_status_exit_code_evidence_or_order(self, tmp_path: Path) -> None:
        steps = [
            a_step("lint", "import sys; sys.exit(3)"),
            a_step("docs", "pass", folder="absent"),
            a_step("test", "pass"),
        ]
        gate = self._gate(tmp_path, steps, clock=self._clock())
        asyncio.run(gate.execute())
        assert [(v.name, v.status, v.exit_code, v.evidence) for v in gate.verdicts] == [
            ("python-lint", DoneStatus.FAILED, 3, "python-lint"),
            ("python-docs-absent", DoneStatus.NOT_APPLICABLE, None, None),
            ("python-test", DoneStatus.PASSED, 0, "python-test"),
        ]
