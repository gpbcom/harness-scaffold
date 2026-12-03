from __future__ import annotations

# Standard library imports
import fcntl
import os
import re
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Iterator, List, Optional, TextIO, Tuple

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.models.exceptions import SESlotWaitError


class SlotLock:
    """A machine-wide counting semaphore: a number of slot files under git's common directory, each held by ``flock``.

    Attributes:
        LOCK_FOLDER (str): The folder of the harness's locks, in the state folder of git's common directory.
        SUBFOLDER (str): The folder of this lock's slots under ``LOCK_FOLDER``, empty for a slot right in it.
        WHAT (str): What the lock is called in the messages.
        HELD_ENV (str): The variable that tells a holder's child processes that their parent holds a slot, so that a
            harness command started under it takes none; empty when the lock has no such variable.
        WAITING_PREFIX (str): The start of the name of the file a waiting process writes beside the slots.
        POLL_S (float): How long a waiting process sleeps between two tries.
        WAIT_LOG_S (float): How often a waiting process says again that it waits.
        repository (CheckRepository): Finds git's common directory.
        folder (Optional[Path]): The folder of the slots, when given; else it is found from the checkout.
        poll_s (float): How long a waiting process sleeps between two tries.
        logger (Logger): Logger instance.

    Notes:
        - The slots are ``<git common dir>/erp/locks/<SUBFOLDER>/<slot>``: every checkout, worktree and clean tree of
          the repository shares git's common directory, so every harness process of the machine finds the same files.
        - **It never deadlocks**: ``fcntl.flock`` belongs to the open file, so the kernel releases a slot when the
          process that holds it ends, killed or not. The holder writes its process, what it runs and its start time in
          the slot file; a waiting process writes the same in ``waiting-<pid>.txt`` beside the slots, removed once it
          holds a slot, and the waiting files of processes that died are swept by the next one to wait.
        - A waiting process tries every slot once, then sleeps ``POLL_S``: no busy loop, and no order between the
          waiting processes but the first to try after a slot frees.
        - Outside a repository there is no other checkout to share the machine with: the work runs without the lock,
          with a warning (TKT-24).
    """

    LOCK_FOLDER: ClassVar[str] = "locks"
    SUBFOLDER: ClassVar[str] = ""
    WHAT: ClassVar[str] = "lock"
    HELD_ENV: ClassVar[str] = ""
    WAITING_PREFIX: ClassVar[str] = "waiting-"
    POLL_S: ClassVar[float] = 2.0
    WAIT_LOG_S: ClassVar[float] = 60.0

    def __init__(
        self,
        repository: Optional[CheckRepository] = None,
        folder: Optional[Path] = None,
        poll_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the lock.

        Args:
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to a new one.
            folder (Optional[Path]): The folder of the slots. Defaults to the one of the checkout the work runs for.
            poll_s (Optional[float]): How long to sleep between two tries. Defaults to ``POLL_S``.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository else CheckRepository()
        self.folder = folder
        self.poll_s = poll_s if poll_s is not None else self.POLL_S
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _slot_names(self) -> List[str]:
        """Return the names of the slot files, one per process that may hold the lock at once.

        Returns:
            List[str]: The names.
        """
        return ["slot.lock"]

    def _try(self, handle: TextIO) -> bool:
        """Try once to take a slot, without waiting.

        Args:
            handle (TextIO): The open slot file.

        Returns:
            bool: True when this process now holds the slot.
        """
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.logger.debug("The slot %s is held.", handle.name)
            return False
        self.logger.debug("Took the slot %s.", handle.name)
        return True

    def _holder(self, path: Path) -> str:
        """Return who holds a slot, as its holder wrote it in the file.

        Args:
            path (Path): The slot file.

        Returns:
            str: The holder's process, what it runs and its start time, or ``unknown``.
        """
        try:
            text = path.read_text(encoding="utf-8").strip()
        except OSError:
            self.logger.debug("The slot %s cannot be read.", path)
            return "unknown"
        return text if text else "unknown"

    def _holders(self, slots: List[Tuple[Path, TextIO]]) -> str:
        """Return who holds each slot, in one line.

        Args:
            slots (List[Tuple[Path, TextIO]]): The slot files and their open handles.

        Returns:
            str: The holders, separated by ``; ``.
        """
        return "; ".join(self._holder(path) for path, _ in slots)

    def _stamp(self, holder: str) -> str:
        """Return the line a holder or a waiting process writes: its process, what it runs and since when.

        Args:
            holder (str): What the process runs, such as ``checks.py T1.40``.

        Returns:
            str: The line.
        """
        return f"pid {os.getpid()}, {holder}, since {datetime.now(UTC).isoformat(timespec='seconds')}"

    def _sweep_waiting(self, folder: Path) -> None:
        """Remove the waiting files of processes that ended without removing theirs.

        Args:
            folder (Path): The folder of the slots.
        """
        for path in folder.glob(f"{self.WAITING_PREFIX}*.txt"):
            match = re.fullmatch(rf"{re.escape(self.WAITING_PREFIX)}(\d+)\.txt", path.name)
            if match is None:
                continue
            try:
                os.kill(int(match.group(1)), 0)
            except ProcessLookupError:
                path.unlink(missing_ok=True)
                self.logger.debug("Removed the waiting file of the ended process %s.", match.group(1))
            except PermissionError:
                continue

    def _acquire(
        self, slots: List[Tuple[Path, TextIO]], folder: Path, holder: str, wait_limit_s: Optional[float]
    ) -> Tuple[TextIO, float]:
        """Take a free slot, waiting as long as it takes or as ``wait_limit_s`` allows, saying who holds them.

        Args:
            slots (List[Tuple[Path, TextIO]]): The slot files and their open handles.
            folder (Path): The folder of the slots.
            holder (str): What this process runs.
            wait_limit_s (Optional[float]): How long it may wait, None for as long as it takes.

        Returns:
            Tuple[TextIO, float]: The handle of the slot taken, and how many seconds this process waited.

        Raises:
            SESlotWaitError: When no slot frees itself within ``wait_limit_s``.
        """
        started = time.monotonic()
        next_log_s = 0.0
        waiting = folder / f"{self.WAITING_PREFIX}{os.getpid()}.txt"
        try:
            while True:
                for _, handle in slots:
                    if self._try(handle):
                        return handle, time.monotonic() - started
                waited = time.monotonic() - started
                if not waiting.exists():
                    self._sweep_waiting(folder)
                    waiting.write_text(f"{self._stamp(holder)}\n", encoding="utf-8")
                if waited >= next_log_s:
                    self.logger.warning(
                        "%s waits %.0f s for the %s %s, held by %s.",
                        holder,
                        waited,
                        self.WHAT,
                        folder,
                        self._holders(slots),
                    )
                    next_log_s = waited + self.WAIT_LOG_S
                if wait_limit_s is not None and waited >= wait_limit_s:
                    holders = self._holders(slots)
                    self.logger.error("%s gave up waiting for the %s after %.0f s.", holder, self.WHAT, waited)
                    raise SESlotWaitError(f"No {self.WHAT} freed itself within {wait_limit_s:.0f} s.", holders)
                time.sleep(self.poll_s)
        finally:
            waiting.unlink(missing_ok=True)

    def _record(self, handle: TextIO, holder: str) -> None:
        """Write in the slot taken who holds it.

        Args:
            handle (TextIO): The slot's open handle.
            holder (str): What this process runs.
        """
        handle.seek(0)
        handle.truncate()
        handle.write(f"{self._stamp(holder)}\n")
        handle.flush()
        self.logger.debug("Recorded %s in the slot %s.", holder, handle.name)

    def _release(self, handle: TextIO) -> None:
        """Empty the slot and release it.

        Args:
            handle (TextIO): The slot's open handle.
        """
        handle.seek(0)
        handle.truncate()
        handle.flush()
        fcntl.flock(handle, fcntl.LOCK_UN)
        self.logger.debug("Emptied and released the slot %s.", handle.name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lock_folder(self, root: Path) -> Optional[Path]:
        """Return the folder of the slots, shared by every checkout and worktree of the repository of a checkout.

        Args:
            root (Path): The checkout.

        Returns:
            Optional[Path]: ``<git common dir>/erp/locks/<SUBFOLDER>``, or None outside a repository.
        """
        if self.folder is not None:
            return self.folder
        common = self.repository.common_dir(root)
        if common is None:
            self.logger.debug("No git common directory: %s has no lock folder.", root)
            return None
        folder = common / self.repository.STATE_FOLDER / self.LOCK_FOLDER
        return folder / self.SUBFOLDER if self.SUBFOLDER else folder

    def slot_paths(self, root: Path) -> List[Path]:
        """Return the slot files of the lock.

        Args:
            root (Path): The checkout.

        Returns:
            List[Path]: The slot files, none outside a repository.
        """
        folder = self.lock_folder(root)
        paths = [folder / name for name in self._slot_names()] if folder is not None else []
        self.logger.debug("The lock has %d slots.", len(paths))
        return paths

    @contextmanager
    def held(self, root: Path, holder: str, wait_limit_s: Optional[float] = None) -> Iterator[float]:
        """Hold a slot for the work of ``holder``, and release it whatever happens.

        Args:
            root (Path): The checkout the work runs for.
            holder (str): What the work is, written in the slot and the messages, such as ``checks.py T1.40``.
            wait_limit_s (Optional[float]): How long to wait for a slot, None for as long as it takes.

        Yields:
            float: How many seconds the work waited for its slot.

        Raises:
            SESlotWaitError: When no slot frees itself within ``wait_limit_s``.
        """
        if self.HELD_ENV and os.environ.get(self.HELD_ENV):
            self.logger.debug("%s runs under a process that holds the %s: it takes none.", holder, self.WHAT)
            yield 0.0
            return
        folder = self.lock_folder(root)
        if folder is None:
            self.logger.warning("No git common directory for %s: %s runs without the %s.", root, holder, self.WHAT)
            yield 0.0
            return
        folder.mkdir(parents=True, exist_ok=True)
        slots = [(path, path.open("a+", encoding="utf-8")) for path in self.slot_paths(root)]
        try:
            handle, waited = self._acquire(slots, folder, holder, wait_limit_s)
            self._record(handle, holder)
            self.logger.info("%s took the %s %s after %.0f s.", holder, self.WHAT, handle.name, waited)
            if self.HELD_ENV:
                os.environ[self.HELD_ENV] = handle.name
            try:
                yield waited
            finally:
                if self.HELD_ENV:
                    os.environ.pop(self.HELD_ENV, None)
                self._release(handle)
                self.logger.debug("%s released the %s %s.", holder, self.WHAT, handle.name)
        finally:
            for _, opened in slots:
                opened.close()
