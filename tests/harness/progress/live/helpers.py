from __future__ import annotations

# Standard library imports
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.progress.report.helpers import a_ticket_run

MODEL = "claude-sonnet-5"
TURN_USAGE = {"input_tokens": 1_000, "output_tokens": 1_000}


def stamp(at: float) -> str:
    """Return a moment as the timestamp of a transcript row."""
    return datetime.fromtimestamp(at).isoformat(timespec="seconds")


def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object:
    """Return one assistant row of a transcript, written at ``at``, with the message ``ident``."""
    message = {"id": ident, "model": MODEL, "usage": TURN_USAGE, "content": content or []}
    return {"timestamp": stamp(at), "message": message}


def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object:
    """Return a ``tool_use`` content item, with the ``timeout`` input of a call that sets one."""
    call: JsonTypes.Object = {"type": "tool_use", "id": ident, "name": name, "input": {}}
    if timeout_ms is not None:
        call["input"] = {"timeout": timeout_ms}
    return call


def a_tool_result(ident: str) -> JsonTypes.Object:
    """Return the ``tool_result`` content item that answers the ``tool_use`` of ``ident``."""
    return {"type": "tool_result", "tool_use_id": ident, "content": "ok"}


def agent_limits(base: Path, limits: Dict[str, int]) -> Path:
    """Write one agent definition per type, with its ``maxTurns``, and return the agents folder."""
    agents = base / "agents"
    agents.mkdir(parents=True, exist_ok=True)
    for agent_type, turns in limits.items():
        (agents / f"{agent_type}.md").write_text(
            f"---\nname: {agent_type}\nmaxTurns: {turns}\n---\n\nThe {agent_type}.\n", encoding="utf-8"
        )
    return agents


def a_state_run(
    config: Path,
    main: Path,
    events: List[JsonTypes.Object],
    transcripts: Dict[str, List[JsonTypes.Object]],
    agent_types: Optional[Dict[str, str]] = None,
    age_s: float = 0,
) -> Path:
    """Write a live run with these journal events and one transcript and meta file per agent, and return it."""
    run = a_ticket_run(config, main, events)
    for stale in run.glob("agent-*"):
        stale.unlink()
    types = agent_types or {}
    for agent, rows in transcripts.items():
        (run / f"agent-{agent}.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        meta = {"model": MODEL, "agentType": types.get(agent, "")}
        (run / f"agent-{agent}.meta.json").write_text(json.dumps(meta), encoding="utf-8")
    moment = time.time() - age_s
    for path in run.iterdir():
        os.utime(path, (moment, moment))
    return run
