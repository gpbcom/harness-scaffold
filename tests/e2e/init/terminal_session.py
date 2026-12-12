from __future__ import annotations

import contextlib
import errno
import fcntl
import os
import re
import select
import signal
import struct
import subprocess
import termios
import time
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Tuple


class TerminalSession:
    """A command run as a child process under a real pseudo-terminal, read and written like a person would."""

    COLUMNS = 120
    ROWS = 40
    ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[=>]")
    DROPPED_VARIABLES = ("CI", "GITHUB_ACTIONS", "NO_COLOR", "COLUMNS", "LINES", "TERM", "HOME", "USERPROFILE")

    def __init__(
        self,
        arguments: Sequence[str],
        cwd: Path,
        home: Path,
        extra_environment: Optional[Mapping[str, str]] = None,
    ) -> None:
        self.arguments = list(arguments)
        self.cwd = cwd
        self.raw = ""
        self.cursor = 0
        self.eof = False
        self.returncode: Optional[int] = None
        real_home = Path(os.environ.get("HOME", str(home)))
        environment: Dict[str, str] = {
            key: value for key, value in os.environ.items() if key not in self.DROPPED_VARIABLES
        }
        environment.setdefault("UV_CACHE_DIR", str(real_home / ".cache" / "uv"))
        environment.update(
            {
                "NO_COLOR": "1",
                "COLUMNS": str(self.COLUMNS),
                "LINES": str(self.ROWS),
                "TERM": "xterm-256color",
                "HOME": str(home),
                "USERPROFILE": str(home),
                "GIT_AUTHOR_NAME": "End to end",
                "GIT_AUTHOR_EMAIL": "e2e@example.com",
                "GIT_COMMITTER_NAME": "End to end",
                "GIT_COMMITTER_EMAIL": "e2e@example.com",
            }
        )
        if extra_environment:
            environment.update(extra_environment)
        cwd.mkdir(parents=True, exist_ok=True)
        home.mkdir(parents=True, exist_ok=True)
        self.master, slave = os.openpty()  # type: ignore[attr-defined, unused-ignore]
        size = struct.pack("HHHH", self.ROWS, self.COLUMNS, 0, 0)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, size)  # type: ignore[attr-defined, unused-ignore]
        self.process = subprocess.Popen(
            self.arguments,
            cwd=cwd,
            env=environment,
            stdin=slave,
            stdout=slave,
            stderr=slave,
            start_new_session=True,
            preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0),  # type: ignore[attr-defined, unused-ignore]
        )
        os.close(slave)

    @property
    def output(self) -> str:
        """Everything written so far, with the terminal control sequences removed."""
        self._pump(0)
        return self._clean(self.raw)

    def _clean(self, text: str) -> str:
        return self.ANSI.sub("", text).replace("\r\n", "\n").replace("\r", "\n")

    def _pump(self, timeout_s: float) -> bool:
        """Read what is available, waiting up to a timeout, and tell whether anything came."""
        if self.eof:
            return False
        ready, _, _ = select.select([self.master], [], [], timeout_s)
        if not ready:
            return False
        try:
            data = os.read(self.master, 65536)
        except OSError as error:
            if error.errno != errno.EIO:
                raise
            data = b""
        if not data:
            self.eof = True
            return False
        self.raw += data.decode("utf-8", errors="replace")
        return True

    def expect_any(self, texts: Sequence[str], timeout_s: float = 60) -> int:
        """Wait for the first of several texts after the last one found, and give its index."""
        deadline = time.monotonic() + timeout_s
        while True:
            cleaned = self._clean(self.raw)
            found: List[Tuple[int, int, int]] = []
            for index, text in enumerate(texts):
                position = cleaned.find(text, self.cursor)
                if position >= 0:
                    found.append((position, index, position + len(text)))
            if found:
                _, index, end = min(found)
                self.cursor = end
                return index
            remaining = deadline - time.monotonic()
            if remaining <= 0 or self.eof:
                raise AssertionError(f"Did not see {list(texts)!r} within {timeout_s} s.\nOutput so far:\n{cleaned}")
            self._pump(min(remaining, 0.2))

    def expect(self, text: str, timeout_s: float = 60) -> None:
        """Wait for a text after the last one found, or fail with the output so far."""
        self.expect_any([text], timeout_s)

    def send(self, line: str) -> None:
        """Type a line and press Enter."""
        os.write(self.master, (line + "\n").encode("utf-8"))

    def interrupt(self) -> None:
        """Press Ctrl+C."""
        os.write(self.master, b"\x03")

    def kill(self) -> None:
        """Kill the process group with SIGKILL, and wait for it."""
        with contextlib.suppress(ProcessLookupError):
            os.killpg(self.process.pid, signal.SIGKILL)  # type: ignore[attr-defined, unused-ignore]
        self.process.wait()
        self.returncode = self.process.returncode

    def wait(self, timeout_s: float = 600) -> int:
        """Wait for the process to end, read the rest of the output and give the exit code."""
        deadline = time.monotonic() + timeout_s
        while self.process.poll() is None:
            if time.monotonic() > deadline:
                self.kill()
                raise AssertionError(f"The command did not end within {timeout_s} s.\nOutput:\n{self.output}")
            self._pump(0.1)
        while self._pump(0.2):
            pass
        self.returncode = self.process.returncode
        return self.process.returncode

    def close(self) -> None:
        """Kill what still runs and release the terminal."""
        if self.process.poll() is None:
            self.kill()
        with contextlib.suppress(OSError):
            os.close(self.master)
