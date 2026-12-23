from __future__ import annotations

import asyncio
import os
import shlex
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict

from hscaffold.module.adoption.screen.application.application import RunningApplication


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def base_url(port: int) -> str:
    return f"http://127.0.0.1:{port}"


def start_command(folder: Path, name: str, source: str, port: int) -> str:
    (folder / name).write_text(source, encoding="utf-8")
    executable = f'"{sys.executable}"' if sys.platform == "win32" else shlex.quote(sys.executable)
    return f"{executable} {name} {port}"


def serving_source(status: int = 200, with_child: bool = False) -> str:
    """Give a server script that prints its pid, and its child's, before it listens on the port of its argument."""
    child = (
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
        "print(f'child pid {child.pid}', flush=True)\n"
        if with_child
        else ""
    )
    return (
        "import os\n"
        "import subprocess\n"
        "import sys\n"
        "import threading\n"
        "from http.server import BaseHTTPRequestHandler, HTTPServer\n"
        "\n"
        "\n"
        "class Handler(BaseHTTPRequestHandler):\n"
        "    def do_GET(self):\n"
        f"        self.send_response({status})\n"
        "        self.send_header('Content-Length', '0')\n"
        "        self.end_headers()\n"
        "\n"
        "    def log_message(self, *arguments):\n"
        "        pass\n"
        "\n"
        "\n"
        "expiry = threading.Timer(120, os._exit, [1])\n"
        "expiry.daemon = True\n"
        "expiry.start()\n"
        "print(f'server pid {os.getpid()}', flush=True)\n"
        f"{child}"
        "HTTPServer(('127.0.0.1', int(sys.argv[1])), Handler).serve_forever()\n"
    )


def silent_source() -> str:
    """Give a script that prints 30 numbered lines, on stdout and stderr in turn, then its pid, and never listens."""
    return (
        "import os\n"
        "import sys\n"
        "import time\n"
        "\n"
        "for number in range(30):\n"
        "    stream = sys.stderr if number % 2 else sys.stdout\n"
        "    print(f'line {number}', file=stream, flush=True)\n"
        "print(f'silent pid {os.getpid()}', flush=True)\n"
        "time.sleep(120)\n"
    )


def exiting_source() -> str:
    return "import sys\nprint('cannot start: no database', file=sys.stderr, flush=True)\nsys.exit(3)\n"


async def printed_pid(application: RunningApplication, prefix: str) -> int:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        for line in list(application.output):
            if line.startswith(f"{prefix} pid "):
                return int(line.split()[-1])
        await asyncio.sleep(0.05)
    raise AssertionError(f"The application never printed its {prefix} pid: {application.output!r}")


def is_alive(pid: int) -> bool:
    if sys.platform == "win32":
        listing = subprocess.run(
            ["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, check=True
        )
        return str(pid) in listing.stdout.split()
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def is_gone(pid: int) -> bool:
    """Wait a little for the system to reap a stopped process, then say whether it is gone."""
    deadline = time.monotonic() + 10
    while is_alive(pid):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.05)
    return True


def folder_files(root: Path) -> Dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}
