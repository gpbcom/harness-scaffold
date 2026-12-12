from __future__ import annotations

# Standard library imports
import subprocess
import sys
import time
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from hscaffold.orchestrator.credit.exception import SECreditFolderError, SECreditLockTimeoutError
from hscaffold.orchestrator.credit.lock.lock import CreditLock


class TestCreditLock:
    SCRIPT: ClassVar[str] = (
        "import sys, time\n"
        "from pathlib import Path\n"
        "from hscaffold.orchestrator.credit.lock.lock import CreditLock\n"
        "lock = CreditLock(Path(sys.argv[1]))\n"
        "lock.acquire(30)\n"
        "print('held', flush=True)\n"
        "time.sleep(60)\n"
    )

    def test_try_acquire_creates_the_missing_folders_and_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "a" / "b" / "credit.lock"
        lock = CreditLock(path)
        try:
            assert lock.try_acquire() is True
            assert path.is_file()
        finally:
            lock.release()

    def test_the_path_is_the_one_given(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        assert CreditLock(path).path == path

    def test_a_second_call_on_the_same_instance_returns_true(self, tmp_path: Path) -> None:
        lock = CreditLock(tmp_path / "credit.lock")
        try:
            assert lock.try_acquire() is True
            assert lock.try_acquire() is True
        finally:
            lock.release()

    def test_a_second_instance_is_refused_until_the_first_releases(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        first = CreditLock(path)
        second = CreditLock(path)
        try:
            assert first.try_acquire() is True
            assert second.try_acquire() is False
            first.release()
            assert second.try_acquire() is True
        finally:
            first.release()
            second.release()

    def test_held_follows_try_acquire_and_release(self, tmp_path: Path) -> None:
        lock = CreditLock(tmp_path / "credit.lock")
        assert lock.held is False
        try:
            lock.try_acquire()
            assert lock.held is True
        finally:
            lock.release()
        assert lock.held is False

    def test_a_refused_instance_does_not_hold(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        first = CreditLock(path)
        second = CreditLock(path)
        try:
            first.try_acquire()
            second.try_acquire()
            assert second.held is False
        finally:
            first.release()
            second.release()

    def test_release_without_holding_does_nothing(self, tmp_path: Path) -> None:
        lock = CreditLock(tmp_path / "credit.lock")
        lock.release()
        assert lock.held is False

    def test_release_keeps_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        lock = CreditLock(path)
        lock.try_acquire()
        lock.release()
        assert path.is_file()

    def test_acquire_takes_a_free_lock(self, tmp_path: Path) -> None:
        lock = CreditLock(tmp_path / "credit.lock")
        try:
            lock.acquire(1.0)
            assert lock.held is True
        finally:
            lock.release()

    def test_acquire_times_out_on_a_path_held_by_another_instance(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        holder = CreditLock(path)
        waiter = CreditLock(path)
        try:
            holder.try_acquire()
            started = time.monotonic()
            with pytest.raises(SECreditLockTimeoutError):
                waiter.acquire(0.3)
            elapsed = time.monotonic() - started
            assert 0.3 <= elapsed < 5.0
        finally:
            holder.release()
            waiter.release()

    def test_a_path_below_a_regular_file_raises_a_folder_error(self, tmp_path: Path) -> None:
        blocker = tmp_path / "plain-file"
        blocker.write_text("x", encoding="utf-8")
        lock = CreditLock(blocker / "sub" / "credit.lock")
        with pytest.raises(SECreditFolderError):
            lock.try_acquire()
        assert lock.held is False

    def test_a_path_with_spaces_and_non_ascii_letters_works(self, tmp_path: Path) -> None:
        path = tmp_path / "dossier crédit" / "verrou été.lock"
        lock = CreditLock(path)
        try:
            assert lock.try_acquire() is True
            assert path.is_file()
        finally:
            lock.release()

    def test_the_system_releases_the_lock_when_its_holder_is_killed(self, tmp_path: Path) -> None:
        path = tmp_path / "credit.lock"
        proc = subprocess.Popen([sys.executable, "-c", self.SCRIPT, str(path)], stdout=subprocess.PIPE, text=True)
        lock = CreditLock(path)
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
