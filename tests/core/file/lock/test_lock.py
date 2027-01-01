from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
import sys
import time
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.lock.exception import SELockTimeoutError, SELockUnavailableError
from hscaffold.core.file.lock.lock import FileLock


class TestFileLock:
    SCRIPT: ClassVar[str] = (
        "import sys, time\n"
        "from pathlib import Path\n"
        "from hscaffold.core.file.lock.lock import FileLock\n"
        "lock = FileLock(Path(sys.argv[1]))\n"
        "lock.acquire(30)\n"
        "print('held', flush=True)\n"
        "time.sleep(60)\n"
    )

    def test_try_acquire_creates_the_missing_folders_and_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "a" / "b" / "credit.lock"
        lock = FileLock(path)
        try:
            assert lock.try_acquire() is True
            assert path.is_file()
        finally:
            lock.release()

    def test_the_path_is_the_one_given(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        assert FileLock(path).path == path

    def test_a_second_call_on_the_same_instance_returns_true(self, tmp_path: Path) -> None:
        lock = FileLock(tmp_path / "credit.lock")
        try:
            assert lock.try_acquire() is True
            assert lock.try_acquire() is True
        finally:
            lock.release()

    def test_a_second_instance_is_refused_until_the_first_releases(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        first = FileLock(path)
        second = FileLock(path)
        try:
            assert first.try_acquire() is True
            assert second.try_acquire() is False
            first.release()
            assert second.try_acquire() is True
        finally:
            first.release()
            second.release()

    def test_held_follows_try_acquire_and_release(self, tmp_path: Path) -> None:
        lock = FileLock(tmp_path / "credit.lock")
        assert lock.held is False
        try:
            lock.try_acquire()
            assert lock.held is True
        finally:
            lock.release()
        assert lock.held is False

    def test_a_refused_instance_does_not_hold(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        first = FileLock(path)
        second = FileLock(path)
        try:
            first.try_acquire()
            second.try_acquire()
            assert second.held is False
        finally:
            first.release()
            second.release()

    def test_release_without_holding_does_nothing(self, tmp_path: Path) -> None:
        lock = FileLock(tmp_path / "credit.lock")
        lock.release()
        assert lock.held is False

    def test_release_keeps_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        lock = FileLock(path)
        lock.try_acquire()
        lock.release()
        assert path.is_file()

    def test_acquire_takes_a_free_lock(self, tmp_path: Path) -> None:
        lock = FileLock(tmp_path / "credit.lock")
        try:
            lock.acquire(1.0)
            assert lock.held is True
        finally:
            lock.release()

    def test_acquire_times_out_on_a_path_held_by_another_instance(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        holder = FileLock(path)
        waiter = FileLock(path)
        try:
            holder.try_acquire()
            started = time.monotonic()
            with pytest.raises(SELockTimeoutError):
                waiter.acquire(0.3)
            elapsed = time.monotonic() - started
            assert 0.3 <= elapsed < 5.0
        finally:
            holder.release()
            waiter.release()

    def test_a_path_below_a_regular_file_is_refused(self, tmp_path: Path) -> None:
        blocker = tmp_path / "plain-file"
        blocker.write_text("x", encoding="utf-8")
        lock = FileLock(blocker / "sub" / "credit.lock")
        with pytest.raises(SELockUnavailableError):
            lock.try_acquire()
        assert lock.held is False

    def test_a_path_with_spaces_and_non_ascii_letters_works(self, tmp_path: Path) -> None:
        path = tmp_path / "dossier crédit" / "verrou été.lock"
        lock = FileLock(path)
        try:
            assert lock.try_acquire() is True
            assert path.is_file()
        finally:
            lock.release()

    def test_the_system_releases_the_lock_when_its_holder_is_killed(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        proc = subprocess.Popen([sys.executable, "-c", self.SCRIPT, str(path)], stdout=subprocess.PIPE, text=True)
        lock = FileLock(path)
        try:
            assert proc.stdout is not None
            assert proc.stdout.readline().strip() == "held"
            assert lock.try_acquire() is False
            proc.kill()
            proc.wait(timeout=30)
            assert lock.try_acquire() is True
        finally:
            proc.kill()
            proc.wait(timeout=30)
            if proc.stdout is not None:
                proc.stdout.close()
            lock.release()

    def test_wait_takes_a_free_lock(self, tmp_path: Path) -> None:
        lock = FileLock(tmp_path / "credit.lock")
        try:
            asyncio.run(lock.wait(1.0))
            assert lock.held is True
        finally:
            lock.release()

    def test_wait_returns_at_once_when_the_instance_already_holds_the_lock(self, tmp_path: Path) -> None:
        lock = FileLock(tmp_path / "credit.lock")
        try:
            assert lock.try_acquire() is True
            asyncio.run(lock.wait(0.0))
            assert lock.held is True
        finally:
            lock.release()

    def test_wait_times_out_on_a_path_held_by_another_instance(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        holder = FileLock(path)
        waiter = FileLock(path)
        try:
            holder.try_acquire()
            started = time.monotonic()
            with pytest.raises(SELockTimeoutError):
                asyncio.run(waiter.wait(0.3))
            elapsed = time.monotonic() - started
            assert 0.3 <= elapsed < 5.0
            assert waiter.held is False
        finally:
            holder.release()
            waiter.release()

    def test_wait_lets_another_coroutine_free_the_lock(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        holder = FileLock(path)
        waiter = FileLock(path)

        async def free_the_holder() -> None:
            await asyncio.sleep(0.2)
            holder.release()

        async def wait_beside_the_release() -> None:
            await asyncio.gather(waiter.wait(5.0), free_the_holder())

        try:
            holder.try_acquire()
            started = time.monotonic()
            asyncio.run(wait_beside_the_release())
            elapsed = time.monotonic() - started
            assert elapsed < 4.0
            assert waiter.held is True
        finally:
            holder.release()
            waiter.release()

    def test_a_path_below_a_regular_file_is_refused_by_wait(self, tmp_path: Path) -> None:
        blocker = tmp_path / "plain-file"
        blocker.write_text("x", encoding="utf-8")
        lock = FileLock(blocker / "sub" / "credit.lock")
        with pytest.raises(SELockUnavailableError):
            asyncio.run(lock.wait(1.0))
        assert lock.held is False
