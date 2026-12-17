from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
import sys
from pathlib import Path
from typing import ClassVar, List

# First-party imports
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


class TestHeavySlot:
    SCRIPT: ClassVar[str] = (
        "import sys, time\n"
        "from pathlib import Path\n"
        "from hscaffold.module.ticket.done.check.slot.slot import HeavySlot\n"
        "slot = HeavySlot(Path(sys.argv[1]), slots=1)\n"
        "assert slot.try_take()\n"
        "print('held', flush=True)\n"
        "time.sleep(60)\n"
    )

    def test_a_third_holder_is_refused_until_one_releases(self, tmp_path: Path) -> None:
        holders: List[HeavySlot] = [HeavySlot(tmp_path) for _ in range(3)]
        try:
            assert holders[0].try_take() is True
            assert holders[1].try_take() is True
            assert holders[2].try_take() is False
            assert holders[2].held is False
            holders[0].release()
            assert holders[2].try_take() is True
            assert holders[2].held is True
        finally:
            for holder in holders:
                holder.release()

    def test_try_take_on_a_holder_with_a_slot_takes_no_second_one(self, tmp_path: Path) -> None:
        first = HeavySlot(tmp_path)
        second = HeavySlot(tmp_path)
        third = HeavySlot(tmp_path)
        try:
            assert first.try_take() is True
            assert first.try_take() is True
            assert second.try_take() is True
            assert third.try_take() is False
        finally:
            for holder in (first, second, third):
                holder.release()

    def test_take_waits_until_another_holder_releases(self, tmp_path: Path) -> None:
        first = HeavySlot(tmp_path, slots=1)
        waiter = HeavySlot(tmp_path, slots=1, poll_interval_s=0.01)

        async def scenario() -> bool:
            assert first.try_take() is True

            async def release_later() -> None:
                await asyncio.sleep(0.1)
                first.release()

            releaser = asyncio.create_task(release_later())
            await asyncio.wait_for(waiter.take(), timeout=30)
            await releaser
            return waiter.held

        try:
            assert asyncio.run(scenario()) is True
        finally:
            first.release()
            waiter.release()

    def test_release_without_a_slot_does_nothing_and_can_be_repeated(self, tmp_path: Path) -> None:
        slot = HeavySlot(tmp_path)
        slot.release()
        assert slot.held is False
        assert slot.try_take() is True
        slot.release()
        slot.release()
        assert slot.held is False

    def test_one_slot_admits_only_one_holder(self, tmp_path: Path) -> None:
        first = HeavySlot(tmp_path, slots=1)
        second = HeavySlot(tmp_path, slots=1)
        try:
            assert first.try_take() is True
            assert second.try_take() is False
        finally:
            first.release()
            second.release()

    def test_a_slot_held_by_a_killed_process_is_free_again(self, tmp_path: Path) -> None:
        proc = subprocess.Popen([sys.executable, "-c", self.SCRIPT, str(tmp_path)], stdout=subprocess.PIPE, text=True)
        slot = HeavySlot(tmp_path, slots=1)
        try:
            assert proc.stdout is not None
            assert proc.stdout.readline().strip() == "held"
            assert slot.try_take() is False
            proc.kill()
            proc.wait(timeout=30)
            assert slot.try_take() is True
        finally:
            proc.kill()
            proc.wait(timeout=30)
            if proc.stdout is not None:
                proc.stdout.close()
            slot.release()

    def test_the_folder_may_be_missing_and_its_path_may_hold_spaces(self, tmp_path: Path) -> None:
        folder = tmp_path / "a folder" / "heavy slots"
        slot = HeavySlot(folder)
        try:
            assert slot.try_take() is True
            assert folder.is_dir()
        finally:
            slot.release()
