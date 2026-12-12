from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

# First-party imports
from tests.harness.throttle.helpers import HOOK, SETTINGS, SWITCHES, alive, payload

Environment = Dict[str, str]


def shared_folder(tmp_path: Path) -> Path:
    """Return the folder both repositories share: the machine's throttle folder under ``XDG_STATE_HOME``."""
    return tmp_path / "state-home" / "hscaffold" / "throttle"


def repository(
    tmp_path: Path, name: str, throttle: bool = True, **settings: Union[int, float]
) -> Tuple[Path, Environment]:
    """Create a git repository and return it with the environment of its hooks, its own settings file included."""
    root = tmp_path / name
    root.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    path = root / "harness.json"
    content: Dict[str, Dict[str, Union[int, float]]] = {"throttle": {**SETTINGS, **settings}} if throttle else {}
    path.write_text(json.dumps(content), encoding="utf-8")
    env = {key: value for key, value in os.environ.items() if key not in SWITCHES}
    env.update(
        {
            "XDG_STATE_HOME": str(tmp_path / "state-home"),
            "HOME": str(tmp_path / "home"),
            "HS_THROTTLE_SETTINGS": str(path),
        }
    )
    return root, env


def agent_payload(root: Path, agent_id: str, **extra: str) -> str:
    """Return the JSON of a hook payload whose ``cwd`` is the repository."""
    return payload(agent_id, cwd=str(root), **extra)


def run_hook(root: Path, env: Environment, command: str, data: str = "") -> subprocess.CompletedProcess[str]:
    """Run a hook command as a process of its own, in the repository's folder."""
    return subprocess.run(
        [sys.executable, str(HOOK), command],
        input=data,
        capture_output=True,
        text=True,
        env=env,
        cwd=root,
        timeout=60,
        check=False,
    )


def start_in(root: Path, env: Environment, agent_id: str) -> subprocess.Popen[str]:
    """Start a SubagentStart hook of the repository without waiting for it."""
    process = subprocess.Popen(
        [sys.executable, str(HOOK), "start"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        cwd=root,
    )
    assert process.stdin is not None
    process.stdin.write(agent_payload(root, agent_id))
    process.stdin.close()
    return process


def timed_start_in(root: Path, env: Environment, agent_id: str) -> float:
    """Run a SubagentStart hook to its end and return how many seconds it held its agent."""
    started = time.monotonic()
    done = run_hook(root, env, "start", agent_payload(root, agent_id))
    assert done.returncode == 0
    assert done.stdout == ""
    return time.monotonic() - started


def stop_in(root: Path, env: Environment, agent_id: str) -> None:
    """Run the SubagentStop hook of an agent."""
    assert run_hook(root, env, "stop", agent_payload(root, agent_id)).returncode == 0


def signal_in(root: Path, env: Environment, agent_id: str, error: str, message: str) -> None:
    """Run the hook that meets an API answer in the repository."""
    done = run_hook(root, env, "signal", agent_payload(root, agent_id, error=error, last_assistant_message=message))
    assert done.returncode == 0


def holders_in(shared: Path) -> Dict[str, int]:
    """Return the live holder process of each running agent, by agent id, from the shared slot files."""
    found: Dict[str, int] = {}
    for path in (shared / "running").glob("slot-*.lock"):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            record = json.loads(text)
            found[str(record["agent"]).rsplit(" ", 1)[-1]] = int(record["pid"])
    return {agent: pid for agent, pid in found.items() if alive(pid)}


def pid_in(shared: Path, agent_id: str, within_s: float = 5) -> Optional[int]:
    """Return the holder of an agent's slot, once the slot file names it."""
    deadline = time.monotonic() + within_s
    while time.monotonic() < deadline:
        found = holders_in(shared).get(agent_id)
        if found:
            return found
        time.sleep(0.05)
    return None


def waiting_in(root: Path, env: Environment, agent_id: str, within_s: float = 15) -> List[str]:
    """Wait until the repository's ``status`` shows an agent waiting, and return its lines."""
    deadline = time.monotonic() + within_s
    lines: List[str] = []
    while time.monotonic() < deadline:
        lines = run_hook(root, env, "status").stdout.splitlines()
        if any(line.startswith("⏳") and agent_id in line for line in lines):
            return lines
        time.sleep(0.05)
    raise AssertionError(f"{agent_id} never waited: {lines}")


def shared_state(shared: Path) -> Dict[str, Union[float, str, List[float]]]:
    """Return the shared state file."""
    loaded: Dict[str, Union[float, str, List[float]]] = json.loads((shared / "state.json").read_text(encoding="utf-8"))
    return loaded
