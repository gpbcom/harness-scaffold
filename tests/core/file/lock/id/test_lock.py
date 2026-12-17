from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.file.lock.exception import SELockTimeoutError
from hscaffold.core.file.lock.id.lock import IdAllocationLock


class TestLock:
    def test_acquire_creates_the_lock_file_with_the_holder_text(self, tmp_path: Path) -> None:
        lock = IdAllocationLock(tmp_path)
        lock.acquire()
        try:
            text = (tmp_path / ".ids.lock").read_text(encoding="utf-8")
            assert text.startswith("pid ")
            assert " since " in text
            assert lock.held is True
            assert lock.holder() == text
        finally:
            lock.release()

    def test_a_free_lock_has_no_holder(self, tmp_path: Path) -> None:
        assert IdAllocationLock(tmp_path).holder() is None

    def test_a_second_lock_times_out_naming_the_holder(self, tmp_path: Path) -> None:
        first = IdAllocationLock(tmp_path)
        first.acquire()
        try:
            second = IdAllocationLock(tmp_path, timeout_s=0.2, poll_interval_s=0.01)
            with pytest.raises(SELockTimeoutError) as raised:
                second.acquire()
            assert "pid " in raised.value.cause
            assert second.held is False
        finally:
            first.release()

    def test_release_removes_the_file_and_twice_is_safe(self, tmp_path: Path) -> None:
        lock = IdAllocationLock(tmp_path)
        lock.acquire()
        lock.release()
        assert not (tmp_path / ".ids.lock").exists()
        lock.release()
        assert lock.held is False

    def test_release_by_a_lock_that_does_not_hold_it_leaves_the_file(self, tmp_path: Path) -> None:
        first = IdAllocationLock(tmp_path)
        first.acquire()
        try:
            IdAllocationLock(tmp_path).release()
            assert (tmp_path / ".ids.lock").is_file()
        finally:
            first.release()

    def test_two_threads_never_overlap(self, tmp_path: Path) -> None:
        events: List[str] = []

        def work(name: str) -> None:
            lock = IdAllocationLock(tmp_path, timeout_s=5.0, poll_interval_s=0.005)
            lock.acquire()
            try:
                events.append(f"{name}-in")
                time.sleep(0.05)
                events.append(f"{name}-out")
            finally:
                lock.release()

        threads = [threading.Thread(target=work, args=(name,)) for name in ("a", "b")]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert len(events) == 4
        assert events[0][0] == events[1][0]
        assert events[2][0] == events[3][0]
