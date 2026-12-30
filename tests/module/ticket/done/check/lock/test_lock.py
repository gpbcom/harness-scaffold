from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
import sys
import time
from pathlib import Path

# First-party imports
from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


def a_lock(folder: Path) -> EndToEndLock:
    """Return an end-to-end lock which polls fast."""
    return EndToEndLock(folder, poll_interval_s=0.05)


def a_free_slot(folder: Path) -> HeavySlot:
    """Return the one slot of ``folder``, with no parent holding it."""
    return HeavySlot(folder, slots=1, poll_interval_s=0.05, environment={})


class TestEndToEndLock:
    def test_a_new_lock_holds_nothing(self, tmp_path: Path) -> None:
        assert EndToEndLock.FILE_NAME == "end-to-end.lock"
        assert not a_lock(tmp_path).held

    def test_try_take_holds_the_lock_until_release(self, tmp_path: Path) -> None:
        lock = a_lock(tmp_path)
        assert lock.try_take()
        assert lock.held
        assert (tmp_path / EndToEndLock.FILE_NAME).exists()
        lock.release()
        assert not lock.held

    def test_a_second_lock_of_the_folder_waits_for_the_first(self, tmp_path: Path) -> None:
        first, second = a_lock(tmp_path), a_lock(tmp_path)
        assert first.try_take()
        try:
            assert not second.try_take()
            assert not second.held
        finally:
            first.release()
        assert second.try_take()
        second.release()

    def test_release_of_a_lock_not_held_does_nothing(self, tmp_path: Path) -> None:
        holder, other = a_lock(tmp_path), a_lock(tmp_path)
        assert holder.try_take()
        try:
            other.release()
            assert holder.held
            assert not a_lock(tmp_path).try_take()
        finally:
            holder.release()

    def test_take_takes_the_heavy_slot_too(self, tmp_path: Path) -> None:
        slot, lock = a_free_slot(tmp_path), a_lock(tmp_path)
        try:
            asyncio.run(lock.take(slot))
            assert slot.held
            assert lock.held
        finally:
            lock.release()
            slot.release()

    def test_take_keeps_a_slot_already_held(self, tmp_path: Path) -> None:
        slot, lock = a_free_slot(tmp_path), a_lock(tmp_path)
        assert slot.try_take()
        try:
            asyncio.run(asyncio.wait_for(lock.take(slot), 30))
            assert lock.held
            assert slot.held
        finally:
            lock.release()
            slot.release()

    def test_the_lock_is_not_taken_while_no_heavy_slot_is_free(self, tmp_path: Path) -> None:
        holder, slot, lock = a_free_slot(tmp_path), a_free_slot(tmp_path), a_lock(tmp_path)
        assert holder.try_take()

        async def scenario() -> None:
            waiting = asyncio.create_task(lock.take(slot))
            await asyncio.sleep(0.3)
            assert not waiting.done()
            assert not lock.held
            other = a_lock(tmp_path)
            assert other.try_take()
            other.release()
            holder.release()
            await asyncio.wait_for(waiting, 30)

        try:
            asyncio.run(scenario())
            assert slot.held
            assert lock.held
        finally:
            lock.release()
            slot.release()
            holder.release()

    def test_the_heavy_slot_is_held_while_the_lock_is_awaited(self, tmp_path: Path) -> None:
        holder, slot, lock = a_lock(tmp_path), a_free_slot(tmp_path), a_lock(tmp_path)
        assert holder.try_take()

        async def scenario() -> None:
            waiting = asyncio.create_task(lock.take(slot))
            await asyncio.sleep(0.3)
            assert not waiting.done()
            assert slot.held
            assert not lock.held
            holder.release()
            await asyncio.wait_for(waiting, 30)

        try:
            asyncio.run(scenario())
            assert lock.held
        finally:
            lock.release()
            slot.release()
            holder.release()

    def test_the_lock_of_a_killed_holder_is_free_again(self, tmp_path: Path) -> None:
        code = "\n".join(
            [
                "import time",
                "from pathlib import Path",
                "from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock",
                f"lock = EndToEndLock(Path({str(tmp_path)!r}))",
                "print(lock.try_take(), flush=True)",
                "time.sleep(120)",
            ]
        )
        lock = a_lock(tmp_path)
        with subprocess.Popen(
            [sys.executable, "-c", code], stdout=subprocess.PIPE, text=True, encoding="utf-8"
        ) as child:
            try:
                assert child.stdout is not None
                assert child.stdout.readline().strip() == "True"
                assert not lock.try_take()
            finally:
                child.kill()
        deadline = time.monotonic() + 30
        while not lock.try_take() and time.monotonic() < deadline:
            time.sleep(0.05)
        assert lock.held
        lock.release()
