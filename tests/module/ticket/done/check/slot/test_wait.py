from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


class TestWait:
    def _slot(self, folder: Path) -> HeavySlot:
        return HeavySlot(folder, slots=1, poll_interval_s=0.01, environment={})

    def test_a_new_slot_has_waited_nothing(self, tmp_path: Path) -> None:
        assert self._slot(tmp_path).waited_s == 0.0

    @pytest.mark.parametrize("method", ["take", "take_within"])
    def test_a_free_slot_is_taken_without_waiting(self, tmp_path: Path, method: str) -> None:
        slot = self._slot(tmp_path)
        try:
            asyncio.run(self._take(slot, method))
            assert slot.held
            assert slot.waited_s == 0.0
        finally:
            slot.release()

    @pytest.mark.parametrize("method", ["take", "take_within"])
    def test_a_slot_held_by_the_parent_is_taken_without_waiting(self, tmp_path: Path, method: str) -> None:
        slot = HeavySlot(tmp_path, slots=1, environment={HeavySlot.ENVIRONMENT_KEY: "held-by-the-parent"})
        asyncio.run(self._take(slot, method))
        assert slot.waited_s == 0.0

    @pytest.mark.parametrize("method", ["take", "take_within"])
    def test_a_waiter_records_the_seconds_it_waited(self, tmp_path: Path, method: str) -> None:
        holder = self._slot(tmp_path)
        waiter = self._slot(tmp_path)

        async def scenario() -> None:
            assert holder.try_take() is True

            async def release_later() -> None:
                await asyncio.sleep(0.2)
                holder.release()

            releaser = asyncio.create_task(release_later())
            await self._take(waiter, method)
            await releaser

        try:
            asyncio.run(scenario())
            assert waiter.held
            assert 0.1 <= waiter.waited_s < 30
        finally:
            holder.release()
            waiter.release()

    @pytest.mark.parametrize("method", ["take", "take_within"])
    def test_a_later_take_that_does_not_wait_sets_the_wait_back_to_zero(self, tmp_path: Path, method: str) -> None:
        holder = self._slot(tmp_path)
        waiter = self._slot(tmp_path)

        async def scenario() -> None:
            assert holder.try_take() is True
            assert await waiter.take_within(0.1) is False
            assert waiter.waited_s > 0.0
            holder.release()
            await self._take(waiter, method)

        try:
            asyncio.run(scenario())
            assert waiter.waited_s == 0.0
        finally:
            holder.release()
            waiter.release()

    def test_a_waiter_that_gives_up_records_the_seconds_it_waited(self, tmp_path: Path) -> None:
        holder = self._slot(tmp_path)
        waiter = self._slot(tmp_path)
        try:
            assert holder.try_take() is True
            assert asyncio.run(waiter.take_within(0.2)) is False
            assert 0.15 <= waiter.waited_s < 30
        finally:
            holder.release()
            waiter.release()

    async def _take(self, slot: HeavySlot, method: str) -> None:
        if method == "take":
            await asyncio.wait_for(slot.take(), timeout=30)
        else:
            assert await slot.take_within(30) is True
