from __future__ import annotations

# Standard library imports
import os
import signal
import subprocess
import sys
import threading
import time
from logging import Logger, getLogger
from pathlib import Path
from types import FrameType
from typing import Callable, ClassVar, Dict, List, Optional, Tuple, Union


class GroupRuns:
    """The runs of the checks' commands, each in its own process group, killed whole when it ends, times out or is cut.

    Attributes:
        GRACE_S (float): How long a group has, after ``SIGTERM``, to end before it gets ``SIGKILL``.
        POLL_S (float): How often a group being killed is looked at.
        TRAPPED (Tuple[int, ...]): The signals that end the harness command through ``SystemExit`` while a command runs,
            so that its ``finally`` blocks kill the group, release the slot and remove the clean tree.
        WATCHDOG (str): The code of the watchdog: it reads ``+<pgid>`` and ``-<pgid>`` lines on stdin, and when stdin
            closes (the harness process ended, however), it kills every group still listed.
        WATCHDOGS (Dict[int, subprocess.Popen[str]]): The watchdog of each harness process, by its process id.
        grace_s (float): How long a group has, after ``SIGTERM``, to end before it gets ``SIGKILL``.
        logger (Logger): Logger instance.

    Notes:
        - **A command's children die with it** (TKT-27): on 2026-12-01 a check that ran out of time was killed alone,
          as ``subprocess.run`` does, and its pytest-xdist workers, its node and docker children kept running, with the
          load at 100 to 150 on 22 cores. Each command now starts a session of its own (``start_new_session``), so
          that ``os.killpg`` reaches every process it started, and the whole group gets ``SIGTERM``, then ``SIGKILL``
          after ``GRACE_S``, when the command times out, when it ends with children left behind, or when the harness
          command is interrupted.
        - **A group outlives no harness process**: a session of its own is out of reach of a kill sent to the harness
          command's group, such as the Bash tool's at its timeout. One watchdog per harness process, in its own
          session too, keeps the list of the running groups on a pipe; the kernel closes the pipe when the harness
          process ends, even by ``SIGKILL``, and the watchdog then kills every group still listed. It ignores
          ``SIGTERM``, ``SIGINT`` and ``SIGHUP``, so that a kill of the whole tree leaves it the time to do so.
    """

    GRACE_S: ClassVar[float] = 5.0
    POLL_S: ClassVar[float] = 0.05
    TRAPPED: ClassVar[Tuple[int, ...]] = (signal.SIGTERM, signal.SIGHUP)
    WATCHDOG: ClassVar[str] = (
        "import os, signal, sys, time\n"
        "for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):\n"
        "    signal.signal(number, signal.SIG_IGN)\n"
        "groups = set()\n"
        "for line in sys.stdin:\n"
        "    word = line.strip()\n"
        "    if word[:1] == '+':\n"
        "        groups.add(int(word[1:]))\n"
        "    elif word[:1] == '-':\n"
        "        groups.discard(int(word[1:]))\n"
        "def alive(group):\n"
        "    try:\n"
        "        os.killpg(group, 0)\n"
        "    except (ProcessLookupError, PermissionError):\n"
        "        return False\n"
        "    return True\n"
        "for number in (signal.SIGTERM, signal.SIGKILL):\n"
        "    for group in [group for group in groups if alive(group)]:\n"
        "        os.killpg(group, number)\n"
        "    deadline = time.monotonic() + float(sys.argv[1])\n"
        "    while any(alive(group) for group in groups) and time.monotonic() < deadline:\n"
        "        time.sleep(0.1)\n"
    )
    WATCHDOGS: ClassVar[Dict[int, subprocess.Popen[str]]] = {}

    def __init__(self, grace_s: Optional[float] = None, logger: Optional[Logger] = None) -> None:
        """Create the runs.

        Args:
            grace_s (Optional[float]): How long a group has to end after ``SIGTERM``. Defaults to ``GRACE_S``.
            logger (Optional[Logger]): Logger instance.
        """
        self.grace_s = grace_s if grace_s is not None else self.GRACE_S
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _group_alive(self, group: int) -> bool:
        """Tell whether a process group still has a process.

        Args:
            group (int): The process group.

        Returns:
            bool: True while one of its processes is alive or not yet reaped.
        """
        try:
            os.killpg(group, 0)
        except (ProcessLookupError, PermissionError):
            self.logger.debug("The process group %d has no process left.", group)
            return False
        self.logger.debug("The process group %d still has a process.", group)
        return True

    def _signal_group(self, group: int, number: int) -> None:
        """Send a signal to every process of a group, if it still has one.

        Args:
            group (int): The process group.
            number (int): The signal.
        """
        try:
            os.killpg(group, number)
        except (ProcessLookupError, PermissionError):
            self.logger.debug("The process group %d has ended.", group)

    def _kill_group(self, process: subprocess.Popen[str]) -> bool:
        """Kill the whole group of a command: ``SIGTERM``, then ``SIGKILL`` after the grace period.

        Args:
            process (subprocess.Popen[str]): The command, the leader of its group.

        Returns:
            bool: True when the group had a process left to kill.
        """
        group = process.pid
        process.poll()
        if not self._group_alive(group):
            return False
        self._signal_group(group, signal.SIGTERM)
        deadline = time.monotonic() + self.grace_s
        while time.monotonic() < deadline:
            process.poll()
            if not self._group_alive(group):
                self.logger.debug("The process group %d ended on SIGTERM.", group)
                return True
            time.sleep(self.POLL_S)
        self._signal_group(group, signal.SIGKILL)
        self.logger.warning("The process group %d did not end within %.0f s of SIGTERM: killed.", group, self.grace_s)
        return True

    def _drain(self, process: subprocess.Popen[str]) -> Tuple[str, str]:
        """Read what a killed command printed, giving up when a process outside its group still holds its pipes.

        Args:
            process (subprocess.Popen[str]): The command, its group killed.

        Returns:
            Tuple[str, str]: Its stdout and stderr, empty when they could not be read.
        """
        try:
            return process.communicate(timeout=self.grace_s)
        except subprocess.TimeoutExpired:
            self.logger.warning("A process outside the group of %d still holds its output: left unread.", process.pid)
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
            return "", ""

    def _watchdog(self) -> Optional[subprocess.Popen[str]]:
        """Return the watchdog of this process, started on first use, or started again when it died.

        Returns:
            Optional[subprocess.Popen[str]]: The watchdog, or None when it cannot start.
        """
        current = self.WATCHDOGS.get(os.getpid())
        if current is not None and current.poll() is None:
            return current
        try:
            started = subprocess.Popen(
                [sys.executable, "-c", self.WATCHDOG, str(self.grace_s)],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                text=True,
                start_new_session=True,
            )
        except OSError as error:
            self.logger.warning("No watchdog for the process groups of the checks (%s).", type(error).__name__)
            return None
        self.WATCHDOGS[os.getpid()] = started
        return started

    def _tell_watchdog(self, line: str) -> None:
        """Send one line to the watchdog: ``+<pgid>`` for a group to watch, ``-<pgid>`` for a group ended.

        Args:
            line (str): The line.
        """
        watchdog = self._watchdog()
        if watchdog is None or watchdog.stdin is None:
            return
        try:
            watchdog.stdin.write(line + "\n")
            watchdog.stdin.flush()
        except (BrokenPipeError, ValueError):
            self.logger.debug("The watchdog of the process groups has ended.")

    def _interrupted(self, number: int, frame: Optional[FrameType]) -> None:
        """End the harness command on a trapped signal, through ``SystemExit``, so that its cleanups run.

        Args:
            number (int): The signal.
            frame (Optional[FrameType]): The frame it interrupted.

        Raises:
            SystemExit: Always, with ``128 + number``, the code of a process ended by that signal.
        """
        self.logger.error("Stopped by signal %d: the running checks' processes are killed.", number)
        raise SystemExit(128 + number)

    def _trap(self) -> Dict[int, Union[Callable[[int, Optional[FrameType]], None], int, None]]:
        """Trap ``SIGTERM`` and ``SIGHUP`` while a command runs, from the main thread only.

        Returns:
            Dict[int, Union[Callable[[int, Optional[FrameType]], None], int, None]]: The handlers replaced, to put
            back.
        """
        if threading.current_thread() is not threading.main_thread():
            self.logger.debug("Not the main thread: no signal is trapped.")
            return {}
        previous: Dict[int, Union[Callable[[int, Optional[FrameType]], None], int, None]] = {}
        for number in self.TRAPPED:
            previous[number] = signal.getsignal(number)
            signal.signal(number, self._interrupted)
        self.logger.debug("Trapped %d signals.", len(previous))
        return previous

    def _untrap(self, previous: Dict[int, Union[Callable[[int, Optional[FrameType]], None], int, None]]) -> None:
        """Put back the handlers ``_trap`` replaced.

        Args:
            previous (Dict[int, Union[Callable[[int, Optional[FrameType]], None], int, None]]): The handlers.
        """
        for number, handler in previous.items():
            signal.signal(number, handler if handler is not None else signal.SIG_DFL)

    ############################
    # Publicly Exposed Methods #
    ############################

    def run_group(
        self, command: List[str], cwd: Path, env: Optional[Dict[str, str]], timeout_s: float
    ) -> Tuple[Optional[int], str]:
        """Run one command in a process group of its own, and leave no process of that group behind.

        Args:
            command (List[str]): The command and its arguments.
            cwd (Path): The folder it runs in.
            env (Optional[Dict[str, str]]): Variables added to the environment, or None for the environment as it is.
            timeout_s (float): How long it may run.

        Returns:
            Tuple[Optional[int], str]: Its exit code, None when it ran out of time, and its stdout and stderr.

        Raises:
            FileNotFoundError: When the command is not installed.
        """
        process = subprocess.Popen(
            command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={**os.environ, **env} if env else None,
            start_new_session=True,
        )
        self._tell_watchdog(f"+{process.pid}")
        previous = self._trap()
        code: Optional[int] = None
        try:
            try:
                out, err = process.communicate(timeout=timeout_s)
                code = process.returncode
            except subprocess.TimeoutExpired:
                self.logger.warning("%s ran past %.0f s: its whole process group is killed.", command[0], timeout_s)
                self._kill_group(process)
                out, err = self._drain(process)
        finally:
            if self._kill_group(process) and code is not None:
                self.logger.debug("%s left processes behind it: they were killed.", command[0])
            if process.poll() is None:
                process.kill()
                process.wait()
            self._untrap(previous)
            self._tell_watchdog(f"-{process.pid}")
        return code, (out + err).strip()
