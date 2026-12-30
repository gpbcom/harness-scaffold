from __future__ import annotations

# Standard library imports
import asyncio
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


def a_free_slot(folder: Path, slots: int = 1) -> HeavySlot:
    """Return a slot with no parent holding one, which polls fast."""
    return HeavySlot(folder, slots=slots, poll_interval_s=0.05, environment={})


def a_child_slot(folder: Path, value: str) -> HeavySlot:
    """Return the slot of a process whose parent holds one."""
    return HeavySlot(folder, slots=1, poll_interval_s=0.05, environment={HeavySlot.ENVIRONMENT_KEY: value})


class TestHeavySlotParent:
    def test_the_environment_variable_of_a_parent_is_hscaffold_heavy_slot(self) -> None:
        assert HeavySlot.ENVIRONMENT_KEY == "HSCAFFOLD_HEAVY_SLOT"

    def test_a_slot_of_a_parent_is_held_at_once_and_takes_no_lock_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "slots"
        slot = a_child_slot(folder, str(tmp_path / "parent.lock"))
        assert slot.parent_held
        assert slot.held
        assert slot.try_take()
        asyncio.run(slot.take())
        assert asyncio.run(slot.take_within(0.2))
        assert not list(folder.glob("*.lock"))

    @pytest.mark.parametrize("environment", [{}, {"HSCAFFOLD_HEAVY_SLOT": ""}], ids=["absent", "empty"])
    def test_without_a_value_no_parent_holds_a_slot(self, tmp_path: Path, environment: Dict[str, str]) -> None:
        slot = HeavySlot(tmp_path / "slots", environment=environment)
        assert not slot.parent_held
        assert not slot.held

    def test_the_environment_of_the_process_is_read_when_none_is_given(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(HeavySlot.ENVIRONMENT_KEY, str(tmp_path / "parent.lock"))
        assert HeavySlot(tmp_path / "slots").parent_held

    def test_release_leaves_the_lock_of_the_parent(self, tmp_path: Path) -> None:
        folder = tmp_path / "slots"
        parent = a_free_slot(folder)
        assert parent.try_take()
        try:
            child = a_child_slot(folder, "held")
            assert child.try_take()
            child.release()
            assert parent.held
            assert not a_free_slot(folder).try_take()
        finally:
            parent.release()

    def test_apply_gives_the_path_of_the_taken_lock(self, tmp_path: Path) -> None:
        slot = a_free_slot(tmp_path / "slots")
        assert slot.try_take()
        environment: Dict[str, str] = {}
        try:
            slot.apply(environment)
        finally:
            slot.release()
        assert environment == {HeavySlot.ENVIRONMENT_KEY: str(tmp_path / "slots" / "heavy-1.lock")}

    def test_apply_passes_the_inherited_value_on(self, tmp_path: Path) -> None:
        environment: Dict[str, str] = {}
        a_child_slot(tmp_path / "slots", "the parent's lock").apply(environment)
        assert environment == {HeavySlot.ENVIRONMENT_KEY: "the parent's lock"}

    def test_apply_sets_nothing_when_no_slot_is_held(self, tmp_path: Path) -> None:
        environment = {"OTHER": "value"}
        a_free_slot(tmp_path / "slots").apply(environment)
        assert environment == {"OTHER": "value"}

    def test_a_child_process_of_the_holder_of_every_slot_does_not_wait(self, tmp_path: Path) -> None:
        folder = tmp_path / "slots"
        parent = a_free_slot(folder)
        assert parent.try_take()
        code = "\n".join(
            [
                "import asyncio",
                "from pathlib import Path",
                "from hscaffold.module.ticket.done.check.slot.slot import HeavySlot",
                f"slot = HeavySlot(Path({str(folder)!r}), slots=1, poll_interval_s=0.05)",
                "asyncio.run(slot.take())",
                "print(slot.held, slot.parent_held)",
                "slot.release()",
            ]
        )
        try:
            environment = dict(os.environ)
            parent.apply(environment)
            done = subprocess.run(
                [sys.executable, "-c", code],
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=60,
                check=True,
            )
            assert done.stdout.split() == ["True", "True"]
            assert not a_free_slot(folder).try_take()
        finally:
            parent.release()

    def test_take_within_gives_up_when_every_slot_is_held(self, tmp_path: Path) -> None:
        folder = tmp_path / "slots"
        holders = [a_free_slot(folder, slots=2), a_free_slot(folder, slots=2)]
        assert all(holder.try_take() for holder in holders)
        slot = a_free_slot(folder, slots=2)
        try:
            assert not asyncio.run(slot.take_within(0.2))
            assert not slot.held
        finally:
            for holder in holders:
                holder.release()

    def test_take_within_takes_a_free_slot(self, tmp_path: Path) -> None:
        folder = tmp_path / "slots"
        holder = a_free_slot(folder, slots=2)
        assert holder.try_take()
        slot = a_free_slot(folder, slots=2)
        try:
            assert asyncio.run(slot.take_within(0.2))
            assert slot.held
        finally:
            slot.release()
            holder.release()
