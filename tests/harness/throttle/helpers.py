from __future__ import annotations

# Standard library imports
import contextlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union

ROOT = Path(__file__).resolve().parents[3]
HOOK = ROOT / ".claude" / "hooks" / "throttle.py"
SETTINGS: Dict[str, Union[int, float]] = {
    "max_running": 0,
    "max_starts_per_minute": 0,
    "start_window_s": 60,
    "backoff_first_s": 30,
    "backoff_max_s": 600,
    "wait_limit_s": 60,
    "max_hold_s": 120,
    "poll_s": 0.05,
}
SWITCHES = ("HS_THROTTLE", "HS_THROTTLE_DIR", "HS_THROTTLE_SETTINGS", "HS_HARNESS_LOG_LEVEL")


def throttle_env(base: Path, **settings: Union[int, float]) -> Dict[str, str]:
    """Return the environment of a hook process: the throttle's folder in ``base`` and its settings there."""
    base.mkdir(parents=True, exist_ok=True)
    path = base / "harness.json"
    path.write_text(json.dumps({"throttle": {**SETTINGS, **settings}}), encoding="utf-8")
    env = {key: value for key, value in os.environ.items() if key not in SWITCHES}
    env.update({"HS_THROTTLE_DIR": str(base / "state"), "HS_THROTTLE_SETTINGS": str(path)})
    return env


def payload(agent_id: str, agent_type: str = "implementer", **extra: str) -> str:
    """Return the JSON a Claude Code hook gets on stdin for an agent."""
    return json.dumps({"agent_id": agent_id, "agent_type": agent_type, "hook_event_name": "probe", **extra})


def hook(
    env: Dict[str, str], command: str, data: str = "", options: Sequence[str] = (), timeout_s: float = 60
) -> subprocess.CompletedProcess[str]:
    """Run the throttle's hook command file as Claude Code does: the payload on stdin."""
    return subprocess.run(
        [sys.executable, str(HOOK), command, *options],
        input=data,
        capture_output=True,
        text=True,
        env=env,
        timeout=timeout_s,
        check=False,
    )


def start_hook(env: Dict[str, str], agent_id: str) -> subprocess.Popen[str]:
    """Start a SubagentStart hook in its own process, as a session does, without waiting for it."""
    process = subprocess.Popen(
        [sys.executable, str(HOOK), "start"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    assert process.stdin is not None
    process.stdin.write(payload(agent_id))
    process.stdin.close()
    return process


def finish(process: subprocess.Popen[str], timeout_s: float = 30) -> str:
    """Wait for a hook process, check it exited 0 and printed nothing on stdout, and return its stderr."""
    assert process.wait(timeout_s) == 0
    assert process.stdout is not None
    assert process.stderr is not None
    out, err = process.stdout.read(), process.stderr.read()
    process.stdout.close()
    process.stderr.close()
    assert out == ""
    return err


def holders(base: Path) -> Dict[str, int]:
    """Return the holder process of each running agent, by agent id, from the slot files."""
    found: Dict[str, int] = {}
    for path in (base / "state" / "running").glob("slot-*.lock"):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            record = json.loads(text)
            found[str(record["agent"]).rsplit(" ", 1)[-1]] = int(record["pid"])
    return {agent: pid for agent, pid in found.items() if alive(pid)}


def alive(pid: int) -> bool:
    """Tell whether a process runs: it exists and is no zombie."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:
        return Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return False


def kill_holders(base: Path) -> None:
    """Kill every holder a test left running."""
    for pid in holders(base).values():
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)


def wait_until_waiting(env: Dict[str, str], agent_id: str, within_s: float = 15) -> List[str]:
    """Wait until ``throttle.py status`` shows an agent waiting, and return its lines."""
    deadline = time.monotonic() + within_s
    lines: List[str] = []
    while time.monotonic() < deadline:
        lines = hook(env, "status").stdout.splitlines()
        if any(line.startswith("⏳") and agent_id in line for line in lines):
            return lines
        time.sleep(0.05)
    raise AssertionError(f"{agent_id} never waited: {lines}")


def state(base: Path) -> Dict[str, Union[float, str, List[float]]]:
    """Return the throttle's shared state file."""
    loaded: Dict[str, Union[float, str, List[float]]] = json.loads(
        (base / "state" / "state.json").read_text(encoding="utf-8")
    )
    return loaded


def timed_start(env: Dict[str, str], agent_id: str) -> float:
    """Run a SubagentStart hook to its end and return how many seconds it held its agent."""
    started = time.monotonic()
    assert hook(env, "start", payload(agent_id)).returncode == 0
    return time.monotonic() - started


def a_session(env: Dict[str, str], agent_id: str) -> subprocess.Popen[str]:
    """Start a stand-in Claude Code session: a process that runs the SubagentStart hook of one agent, then lives on."""
    script = (
        "import subprocess, sys, time\n"
        "subprocess.run([sys.executable, sys.argv[1], 'start'], input=sys.argv[2], text=True, check=True)\n"
        "print('started', flush=True)\n"
        "time.sleep(120)\n"
    )
    session = subprocess.Popen(
        [sys.executable, "-c", script, str(HOOK), payload(agent_id)], stdout=subprocess.PIPE, text=True, env=env
    )
    assert session.stdout is not None
    assert session.stdout.readline().strip() == "started"
    return session


def pid_of(base: Path, agent_id: str, within_s: float = 5) -> Optional[int]:
    """Return the holder of an agent's running slot, once its slot file names it."""
    deadline = time.monotonic() + within_s
    while time.monotonic() < deadline:
        found = holders(base).get(agent_id)
        if found:
            return found
        time.sleep(0.05)
    return None
