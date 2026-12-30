from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from tests.module.ticket.done.check.gate.helpers import a_gate, a_step, a_tree


def a_free_slot(folder: Path) -> HeavySlot:
    """Return one of the two slots of ``folder``, with no parent holding one."""
    return HeavySlot(folder, slots=2, poll_interval_s=0.05, environment={})


def recording(record: Path, pause_s: float) -> str:
    """Return the code of a step which writes its times and its heavy slot to ``record``."""
    return "\n".join(
        [
            "import json, os, time",
            "from pathlib import Path",
            "start = time.time()",
            f"time.sleep({pause_s})",
            "data = {'start': start, 'end': time.time(), 'slot': os.environ.get('HSCAFFOLD_HEAVY_SLOT')}",
            f"Path({str(record)!r}).write_text(json.dumps(data), encoding='utf-8')",
        ]
    )


class TestDoneGateEndToEnd:
    def _gate(self, root: Path, slots: Path, record: Path) -> DoneGate:
        step = a_step("e2e", recording(record, 0.5), heavy=True)
        return a_gate(root, a_tree(root), [step], slot=a_free_slot(slots))

    def test_two_gates_hold_a_slot_each_and_never_run_their_end_to_end_steps_together(self, tmp_path: Path) -> None:
        slots = tmp_path / "slots"
        records = [tmp_path / "one.json", tmp_path / "two.json"]
        gates = [
            self._gate(tmp_path / "one", slots, records[0]),
            self._gate(tmp_path / "two", slots, records[1]),
        ]

        async def scenario() -> None:
            await asyncio.wait_for(asyncio.gather(*(gate.execute() for gate in gates)), 90)

        asyncio.run(scenario())
        assert [gate.verdicts[0].status for gate in gates] == [DoneStatus.PASSED, DoneStatus.PASSED]
        ran = sorted(
            (json.loads(record.read_text(encoding="utf-8")) for record in records), key=lambda data: data["start"]
        )
        assert ran[0]["end"] <= ran[1]["start"]
        assert all(data["slot"] for data in ran)
        assert ran[0]["slot"] != ran[1]["slot"]

    def test_an_end_to_end_step_waits_for_the_lock_of_another_holder(self, tmp_path: Path) -> None:
        slots = tmp_path / "slots"
        record = tmp_path / "record.json"
        gate = self._gate(tmp_path, slots, record)
        holder = EndToEndLock(slots)
        assert holder.try_take()

        async def scenario() -> None:
            running = asyncio.create_task(gate.execute())
            await asyncio.sleep(1.0)
            assert not running.done()
            assert not record.exists()
            holder.release()
            await asyncio.wait_for(running, 60)

        try:
            asyncio.run(scenario())
        finally:
            holder.release()
        assert record.exists()

    def test_a_gate_with_no_end_to_end_step_takes_no_end_to_end_lock(self, tmp_path: Path) -> None:
        slots = tmp_path / "slots"
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("test", "pass", heavy=True)], slot=a_free_slot(slots))
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.PASSED
        assert not (slots / EndToEndLock.FILE_NAME).exists()

    def test_a_gate_with_no_end_to_end_step_does_not_wait_for_the_lock(self, tmp_path: Path) -> None:
        slots = tmp_path / "slots"
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("test", "pass", heavy=True)], slot=a_free_slot(slots))
        holder = EndToEndLock(slots)
        assert holder.try_take()

        async def scenario() -> None:
            await asyncio.wait_for(gate.execute(), 60)

        try:
            asyncio.run(scenario())
        finally:
            holder.release()
        assert gate.verdicts[0].status == DoneStatus.PASSED

    def test_neither_lock_is_held_after_close(self, tmp_path: Path) -> None:
        slots = tmp_path / "slots"
        slot = a_free_slot(slots)
        lock = EndToEndLock(slots, poll_interval_s=0.05)
        gate = DoneGate(
            steps=[a_step("e2e", "raise SystemExit(1)", heavy=True)],
            tree=a_tree(tmp_path),
            evidence=EvidenceFile(tmp_path / "evidence"),
            slot=slot,
            lock=lock,
        )
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.FAILED
        assert not slot.held
        assert not lock.held

    def test_a_gate_stopped_during_its_end_to_end_step_frees_both_locks(self, tmp_path: Path) -> None:
        slots = tmp_path / "slots"
        marker = tmp_path / "started"
        code = f"import time; from pathlib import Path; Path({str(marker)!r}).touch(); time.sleep(120)"
        slot = a_free_slot(slots)
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("e2e", code, heavy=True)], slot=slot)

        async def scenario() -> None:
            running = asyncio.create_task(gate.execute())
            for _ in range(600):
                if marker.exists():
                    break
                await asyncio.sleep(0.05)
            assert marker.exists()
            assert not EndToEndLock(slots).try_take()
            running.cancel()
            await asyncio.wait([running], timeout=30)

        asyncio.run(scenario())
        assert not slot.held
        other = EndToEndLock(slots)
        assert other.try_take()
        other.release()
