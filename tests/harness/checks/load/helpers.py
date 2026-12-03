from __future__ import annotations

# Standard library imports
import contextlib
import os
import signal
import time
from pathlib import Path
from typing import Dict, List, Tuple

HELD_ENV = "HS_HEAVY_SLOT_HELD"
SLOTS_ENV = "HS_HEAVY_SLOTS"
SCRIPTS = Path(__file__).resolve().parents[4] / ".claude" / "scripts"

# Holds a heavy-work slot of the folder argv[1] as argv[2] for argv[3] seconds, writing when it enters and leaves.
SLOT_HOLDER = (
    "import sys, time\n"
    "from pathlib import Path\n"
    "from bootstrap_harness.checks.load.heavy_slots import HeavySlots\n"
    "folder, name, hold_s, log = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]), Path(sys.argv[4])\n"
    "with HeavySlots(folder=folder, poll_s=0.02).held(folder, name):\n"
    "    with log.open('a', encoding='utf-8') as out:\n"
    "        out.write(f'in {name} {time.monotonic()}\\n')\n"
    "    print('held', flush=True)\n"
    "    time.sleep(hold_s)\n"
    "    with log.open('a', encoding='utf-8') as out:\n"
    "        out.write(f'out {name} {time.monotonic()}\\n')\n"
)

# Starts a grandchild that sleeps 120 s with no pipe of its parent, writes its pid to argv[1], then sleeps argv[2] s.
SPAWNER = (
    "import subprocess, sys, time\n"
    "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'],\n"
    "    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
    "with open(sys.argv[1], 'w', encoding='utf-8') as out:\n"
    "    out.write(str(child.pid))\n"
    "time.sleep(float(sys.argv[2]))\n"
)

# A harness process: runs SPAWNER (argv[1]) through CheckCommands, writing the grandchild's pid to argv[2].
HARNESS_PROCESS = (
    "import sys\n"
    "from pathlib import Path\n"
    "from bootstrap_harness.checks.check_commands import CheckCommands\n"
    "CheckCommands().run([sys.executable, '-c', sys.argv[1], sys.argv[2], '120'], Path.cwd())\n"
)


def child_env(**extra: str) -> Dict[str, str]:
    """Return the environment of a child harness process: the harness's scripts importable, no slot held."""
    env = {key: value for key, value in os.environ.items() if key not in (HELD_ENV, SLOTS_ENV)}
    env["PYTHONPATH"] = str(SCRIPTS)
    env.update(extra)
    return env


def alive(pid: int) -> bool:
    """Tell whether a process runs: it exists and is no zombie waiting to be reaped."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    stat = Path(f"/proc/{pid}/stat")
    try:
        return stat.read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return False


def dead_within(pid: int, within_s: float) -> bool:
    """Wait up to ``within_s`` for a process to end, and tell whether it did."""
    deadline = time.monotonic() + within_s
    while time.monotonic() < deadline:
        if not alive(pid):
            return True
        time.sleep(0.05)
    return not alive(pid)


def kill_quietly(pid: int) -> None:
    """Kill a process the test left running, if any."""
    with contextlib.suppress(ProcessLookupError):
        os.kill(pid, signal.SIGKILL)


def read_pid(path: Path, within_s: float = 10.0) -> int:
    """Wait for a pid file to be written and return its pid."""
    deadline = time.monotonic() + within_s
    while time.monotonic() < deadline:
        text = path.read_text(encoding="utf-8").strip() if path.is_file() else ""
        if text:
            return int(text)
        time.sleep(0.05)
    raise AssertionError(f"{path} was never written")


def events(log: Path) -> List[Tuple[float, str, str]]:
    """Return the entries and exits of the slot holders, in time order: ``(time, in|out, name)``."""
    found = []
    for line in log.read_text(encoding="utf-8").splitlines():
        kind, name, at = line.split()
        found.append((float(at), kind, name))
    return sorted(found)


def most_at_once(log: Path) -> int:
    """Return how many slot holders held a slot at the same time, at most."""
    current = highest = 0
    for _, kind, _ in events(log):
        current += 1 if kind == "in" else -1
        highest = max(highest, current)
    return highest
