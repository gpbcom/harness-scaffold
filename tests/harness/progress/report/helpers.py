from __future__ import annotations

# Standard library imports
import json
import os
import re
import time
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.tickets.helpers import APPROVED, CHECK_PLAN_ENV, CLOSED_ENV, GIT_ENV, GRAPH_ENV, make_repo

TICKET = "T9.01"
RUN_ID = "wf_ticket_run_probe"
USAGE = {"input_tokens": 1_000, "output_tokens": 20_000}
PHASES = ["Gate", "Waves", "Verify", "Review", "Finish"]
PULL_REQUESTS = [{"number": 7, "title": "Harness: probe", "labels": [{"name": "automerge"}]}]
CHECKS = "ruff\tpass\t1m\thttps://ci/1\nmypy\tpass\t2m\thttps://ci/2\npytest\tpending\t0\thttps://ci/3\n"
SECTIONS = [
    "## 🧭 Milestone",
    "## ✋ Waiting tickets",
    "## 👥 Live runs",
    "## 🌿 Worktrees, background branches and pull requests",
    "## 🖥️ Machine",
    "## ⏱️ Running for",
]


def stub_tools(base: Path, monkeypatch: pytest.MonkeyPatch, gh_works: bool = True) -> None:
    """Put a ``gh`` and a ``docker`` of the test first on PATH: no test asks GitHub or the Docker daemon."""
    tools = base / "bin"
    tools.mkdir(exist_ok=True)
    (tools / "pulls.json").write_text(json.dumps(PULL_REQUESTS), encoding="utf-8")
    (tools / "checks.txt").write_text(CHECKS, encoding="utf-8")
    if gh_works:
        gh = (
            "#!/bin/sh\n"
            f'if [ "$2" = list ]; then cat "{tools}/pulls.json"; exit 0; fi\n'
            f'if [ "$2" = checks ]; then cat "{tools}/checks.txt"; exit 8; fi\n'
            "exit 1\n"
        )
    else:
        gh = "#!/bin/sh\necho 'error connecting to api.github.com' >&2\nexit 1\n"
    (tools / "gh").write_text(gh, encoding="utf-8")
    (tools / "docker").write_text("#!/bin/sh\necho c1\necho c2\n", encoding="utf-8")
    for name in ("gh", "docker"):
        (tools / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{tools}{os.pathsep}{os.environ['PATH']}")


def a_repository(base: Path, monkeypatch: pytest.MonkeyPatch, gh_works: bool = True) -> Path:
    """Return a main checkout of the ticket fixture, its environment set as ``tickets.py`` reads it."""
    main = make_repo(base)
    for name, value in GIT_ENV.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv(GRAPH_ENV, str(base / "graph.json"))
    monkeypatch.setenv(CHECK_PLAN_ENV, "true")
    monkeypatch.setenv(CLOSED_ENV, "")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(base / "config"))
    monkeypatch.delenv("HS_USAGE_CACHE", raising=False)
    stub_tools(base, monkeypatch, gh_works)
    return main


def running_ticket(main: Path, task_ids: List[str], integrated: List[str]) -> None:
    """Give TICKET an approved plan of ``task_ids`` and record it running with ``integrated`` (ticket_tree.py)."""
    folder = main / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True, exist_ok=True)
    tasks = [{"id": task, "title": task, "agent": "implementer", "depends_on": [], "files": []} for task in task_ids]
    (folder / "PLAN.md").write_text(
        f"# {TICKET}: Plan\n\n{APPROVED}\n\n```json\n{json.dumps(tasks, indent=2)}\n```\n", encoding="utf-8"
    )
    state = main / ".git" / "erp" / TICKET
    state.mkdir(parents=True, exist_ok=True)
    content = {"ticket": TICKET, "integrated": integrated, "paths": [f"docs/tickets/{TICKET}/"], "home": str(main)}
    (state / "state.json").write_text(json.dumps(content), encoding="utf-8")


def a_ticket_run(config: Path, main: Path, events: List[JsonTypes.Object], age_s: float = 0) -> Path:
    """Write a live ``ticket-run`` run of TICKET, as Claude Code keeps it, and return its folder."""
    session = config / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(main.resolve())) / "session"
    scripts = session / "workflows" / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    phases = "".join(f"    {{ title: '{phase}', detail: 'probe' }},\n" for phase in PHASES)
    (scripts / f"ticket-run-{RUN_ID}.js").write_text(
        f"export const meta = {{\n  name: 'ticket-run',\n  phases: [\n{phases}  ],\n}}\n", encoding="utf-8"
    )
    run = session / "subagents" / "workflows" / RUN_ID
    run.mkdir(parents=True, exist_ok=True)
    journal = run / "journal.jsonl"
    journal.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
    (run / "agent-a1.meta.json").write_text(json.dumps({"model": "claude-haiku-5"}), encoding="utf-8")
    rows = [(f"2026-11-28T10:0{minute}:0{second}", f"m{minute}") for minute, second in ((0, 0), (4, 5))]
    (run / "agent-a1.jsonl").write_text(
        "".join(
            json.dumps({"timestamp": stamp, "message": {"id": ident, "model": "claude-haiku-5", "usage": USAGE}}) + "\n"
            for stamp, ident in rows
        ),
        encoding="utf-8",
    )
    moment = time.time() - age_s
    for path in run.iterdir():
        os.utime(path, (moment, moment))
    return run


def started(key: str, label: str, phase: str, agent: Optional[str] = None) -> JsonTypes.Object:
    return {"type": "started", "key": key, "label": f"{TICKET} {label}", "phase": phase, "agentId": agent or key}


def returned(key: str, result: JsonTypes.Object) -> JsonTypes.Object:
    return {"type": "result", "key": key, "result": result}


def gate_done_verify_running() -> List[JsonTypes.Object]:
    """A re-run of TICKET: the gate passed, no wave ran (every task integrated before), the verifier works."""
    return [
        {"type": "launched"},
        started("a1", "gate runner", "Gate"),
        returned("a1", {"status": "done"}),
        started("a2", "verifier", "Verify"),
    ]
