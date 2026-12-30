from __future__ import annotations

# Standard library imports
import getpass
import os
import re
import shutil
import tempfile
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional


class StalePytestRuns:
    """The folders that pytest runs killed before their end left in ``/tmp/pytest-of-<user>`` (TKT-27, L-204).

    Attributes:
        RUN_NAME (re.Pattern[str]): The name of the folder of one pytest run, ``pytest-<n>``.
        GARBAGE_PREFIX (str): The start of the name pytest gives a folder it is removing.
        LOCK_NAME (str): The file pytest writes its process id in while the run lives.
        TEMP_ROOT_VARIABLE (str): The variable that moves pytest's temporary root, as pytest reads it.
        DEAD_QUIET_S (int): How long a folder whose run is gone must be left unwritten before it is removed.
        UNLOCKED_QUIET_S (int): How long a folder with no process id must be left unwritten before it is removed.
        root (Optional[Path]): The folder to sweep, or None for the one pytest uses.
        logger (Logger): Logger instance.

    Notes:
        - pytest gives every run without ``--basetemp`` a numbered folder, ``pytest-<n>``, holding a ``.lock`` file
          with its process id (``create_cleanup_lock`` of ``_pytest/pathlib.py``), removed when the run ends. Its own
          cleanup keeps the three newest folders, and never removes one whose lock is under three days old, so every
          run killed by a timeout left its whole folder: on 2026-12-30 one run of the whole suite, its xdist workers'
          35,245 ``log-state`` folders included, held 648,000 of the 1,048,576 inodes of ``/tmp``, and the folders of
          the others filled it.
        - **A live run's folder is never removed**: a folder whose lock names a running process is kept, whatever its
          age. A folder whose process is gone goes once it has been left unwritten for ``DEAD_QUIET_S``; one with no
          process id (a run that ended, or one made with ``tmp_path_retention_policy = "none"``) once left unwritten
          for ``UNLOCKED_QUIET_S``, three times the tests' own timeout. Written means the folder or one of the entries
          right under it changed, as each test makes its folder there, or under its xdist worker's folder there.
        - Only ``pytest-<n>`` and ``garbage-*`` folders are swept; ``pytest-current`` and every other name are left.
        - **The sweep never fails a run** (TKT-24): a folder that cannot be read or removed is a warning.
    """

    RUN_NAME: ClassVar[re.Pattern[str]] = re.compile(r"pytest-\d+")
    GARBAGE_PREFIX: ClassVar[str] = "garbage-"
    LOCK_NAME: ClassVar[str] = ".lock"
    TEMP_ROOT_VARIABLE: ClassVar[str] = "PYTEST_DEBUG_TEMPROOT"
    DEAD_QUIET_S: ClassVar[int] = 120
    UNLOCKED_QUIET_S: ClassVar[int] = 900

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the sweep.

        Args:
            root (Optional[Path]): The folder to sweep. Defaults to the one pytest uses, read at each sweep.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _candidate(self, folder: Path) -> bool:
        """Tell whether an entry of the root is a folder of a pytest run, or one pytest was removing.

        Args:
            folder (Path): The entry.

        Returns:
            bool: True for a real folder named ``pytest-<n>`` or ``garbage-*``.
        """
        named = bool(self.RUN_NAME.fullmatch(folder.name)) or folder.name.startswith(self.GARBAGE_PREFIX)
        return named and not folder.is_symlink() and folder.is_dir()

    def _lock_pid(self, folder: Path) -> Optional[int]:
        """Return the process id a run's lock holds.

        Args:
            folder (Path): The run's folder.

        Returns:
            Optional[int]: The process id, or None when there is no lock or it holds none.
        """
        try:
            text = (folder / self.LOCK_NAME).read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError):
            self.logger.debug("The folder %s has no readable lock.", folder.name)
            return None
        return int(text) if text.isdigit() else None

    def _process_alive(self, pid: int) -> bool:
        """Tell whether a process with this id is running.

        Args:
            pid (int): The process id.

        Returns:
            bool: True when it runs, or when it exists and belongs to another user.
        """
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            self.logger.debug("The process %d is gone.", pid)
            return False
        except PermissionError:
            self.logger.debug("The process %d belongs to another user.", pid)
            return True
        self.logger.debug("The process %d runs.", pid)
        return True

    def _last_written(self, folder: Path) -> float:
        """Return when a run's folder, or an entry right under it, last changed.

        Args:
            folder (Path): The run's folder.

        Returns:
            float: The newest modification time, in seconds since the epoch.

        Raises:
            OSError: When the folder cannot be read.
        """
        newest = folder.lstat().st_mtime
        with os.scandir(folder) as entries:
            for entry in entries:
                newest = max(newest, entry.stat(follow_symlinks=False).st_mtime)
        self.logger.debug("The folder %s was last written at %.0f.", folder.name, newest)
        return newest

    def _stale(self, folder: Path, now: float) -> bool:
        """Tell whether a run's folder was left by a run that is over and is no longer written.

        Args:
            folder (Path): The run's folder.
            now (float): The time of the sweep, in seconds since the epoch.

        Returns:
            bool: False while its lock names a running process or it was written lately, True otherwise.

        Raises:
            OSError: When the folder cannot be read.
        """
        pid = self._lock_pid(folder)
        if pid is not None and self._process_alive(pid):
            self.logger.debug("The folder %s belongs to the running process %d: kept.", folder.name, pid)
            return False
        quiet_s = now - self._last_written(folder)
        limit_s = self.DEAD_QUIET_S if pid is not None else self.UNLOCKED_QUIET_S
        self.logger.debug("The folder %s was left unwritten for %.0f s, of %d s.", folder.name, quiet_s, limit_s)
        return quiet_s > limit_s

    def _remove(self, folder: Path) -> bool:
        """Remove a run's folder.

        Args:
            folder (Path): The run's folder.

        Returns:
            bool: True when it is gone.
        """
        shutil.rmtree(folder, ignore_errors=True)
        if folder.exists():
            self.logger.warning("Could not remove all of pytest's folder %s.", folder)
            return False
        self.logger.debug("Removed pytest's folder %s.", folder.name)
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def pytest_root(self) -> Path:
        """Return the folder the sweep looks in: the one given, or ``pytest-of-<user>`` where pytest writes.

        Returns:
            Path: ``<PYTEST_DEBUG_TEMPROOT or the temporary folder>/pytest-of-<user>``, as pytest names it.
        """
        if self.root is not None:
            return self.root
        temp = os.environ.get(self.TEMP_ROOT_VARIABLE) or tempfile.gettempdir()
        try:
            user = getpass.getuser()
        except (KeyError, OSError):
            self.logger.debug("No user name: pytest's folder is pytest-of-unknown.")
            user = "unknown"
        return Path(temp).resolve() / f"pytest-of-{user}"

    def sweep(self) -> List[Path]:
        """Remove the folders that pytest runs which are over left behind, and return them.

        Returns:
            List[Path]: The folders removed, sorted by name.
        """
        root = self.pytest_root()
        if not root.is_dir():
            self.logger.debug("No pytest folder at %s: nothing to sweep.", root)
            return []
        try:
            entries = sorted(root.iterdir())
        except OSError as error:
            self.logger.warning("Could not list pytest's folder %s: %s.", root, type(error).__name__)
            return []
        now = time.time()
        removed: List[Path] = []
        for folder in entries:
            if not self._candidate(folder):
                continue
            try:
                stale = self._stale(folder, now)
            except OSError as error:
                self.logger.warning("Could not read pytest's folder %s: %s.", folder, type(error).__name__)
                continue
            if stale and self._remove(folder):
                removed.append(folder)
        if removed:
            self.logger.info("Removed %d folders that ended pytest runs left in %s.", len(removed), root)
        return removed
