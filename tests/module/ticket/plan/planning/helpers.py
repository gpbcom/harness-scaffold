from __future__ import annotations

import io
import json
from asyncio import run
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.ticket.plan.planning import TicketPlanning
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter

TICKET = "T1.01"
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
"""
PHASE_PAGE = """\
# P1: Sample

### <a id="s01"></a>S01: Sample

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T1.01 Sample ticket | A sample, as UC-F5-01 says. | `src/sample/` | The sample works. |
"""
SPECIFICATION = "docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-sample.md"
SOUND_TICKET = """\
# T1.01: Sample ticket

## Roadmap

- **Ticket:** [T1.01](../../specs/00-vision/roadmap/phases/01-p1-sample.md#s01)

## What it delivers

- A sample.

## Specifications

- [UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-sample.md)

## Acceptance criteria

1. The sample works.

## Out of scope

- Nothing else.
"""
BROKEN_TICKET = SOUND_TICKET.replace("uc-f5-01-sample.md", "uc-f5-99-missing.md")
WRITER_ANSWER = {
    "delivers": "A sample.",
    "criteria": "1. The sample works.",
    "sections": "",
    "out-of-scope": "Nothing else.",
    "assumptions": [],
}
SCRIPT = """\
import json, sys
from pathlib import Path

prompt = sys.stdin.read()
agent = prompt.splitlines()[0].replace("Agent:", "").strip()
log = Path({log!r})
number = len(list(log.glob(agent + "-*.txt")))
(log / f"{{agent}}-{{number}}.txt").write_text(prompt, encoding="utf-8")
facts = Path({facts!r})
(log / f"{{agent}}-{{number}}.facts").write_text(str(facts.exists()), encoding="utf-8")
answers = json.loads({answers!r})[agent]
print(answers[min(number, len(answers) - 1)])
"""


def a_task(
    task_id: str,
    agent: str,
    depends_on: Optional[List[str]] = None,
    files: Optional[List[str]] = None,
    brief: str = "Do the work.",
    interface: Optional[str] = None,
) -> Dict[str, JsonValue]:
    """Build one task of the planner's answer, keyed in kebab-case.

    Notes:
        With no ``interface``, a ``test-writer`` task pins one and every other agent's task pins none.
    """
    empty: List[JsonValue] = []
    return {
        "id": task_id,
        "title": f"Task {task_id}",
        "agent": agent,
        "depends-on": list(depends_on) if depends_on is not None else empty,
        "files": list(files) if files is not None else [f"src/{task_id.lower()}.py"],
        "brief": brief,
        "done-when": "It is done.",
        "covers": empty,
        "interface": interface
        if interface is not None
        else (f"The interface of {task_id}." if agent == "test-writer" else ""),
    }


def an_answer(tasks: List[Dict[str, JsonValue]], assumptions: Optional[List[str]] = None) -> str:
    """Build the planner's answer as the JSON text it prints."""
    return json.dumps({"tasks": tasks, "assumptions": assumptions if assumptions is not None else []})


def valid_tasks() -> List[Dict[str, JsonValue]]:
    """Give a plan of three tasks in three waves."""
    return [
        a_task("K01", "test-writer", files=["tests/test_sample.py"]),
        a_task("K02", "implementer", ["K01"], ["src/sample.py"]),
        a_task("K03", "doc-writer", ["K02"], ["README.md"]),
    ]


def cyclic_tasks() -> List[Dict[str, JsonValue]]:
    """Give a plan whose two tasks wait for each other."""
    return [
        a_task("K01", "test-writer", ["K02"], ["tests/test_sample.py"]),
        a_task("K02", "implementer", ["K01"], ["src/sample.py"]),
    ]


def project(root: Path, ticket: Optional[str] = SOUND_TICKET) -> Path:
    """Write the sample project, with its ticket page when one is given, and return the ticket's folder."""
    pages = {
        "harness.yaml": HARNESS_YAML,
        "docs/specs/00-vision/roadmap/phases/01-p1-sample.md": PHASE_PAGE,
        "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json": json.dumps(
            {"tickets": {TICKET: {"deps": [], "sprint": "S01"}}}
        ),
        SPECIFICATION: "# 📝 UC-F5-01 Sample use case\n\nA sample.\n",
    }
    folder = root / "docs" / "tickets" / TICKET
    if ticket is not None:
        pages[f"docs/tickets/{TICKET}/TICKET.md"] = ticket
    for name, text in pages.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return folder


def log_folder(root: Path, name: str) -> Path:
    """Give the folder of the stand-in's logs, beside the project so that a read-only agent writes nothing in it."""
    return root.parent / f"{root.name}-{name}"


def adapter(root: Path, name: str, planner: List[str], writer: Optional[List[str]] = None) -> StandInAiToolAdapter:
    """Build a stand-in tool answering each agent in turn, and logging each prompt in a folder of ``name``."""
    log = log_folder(root, name)
    log.mkdir(parents=True, exist_ok=True)
    answers = {"planner": planner, "ticket-writer": writer if writer is not None else [json.dumps(WRITER_ANSWER)]}
    facts = root / "docs" / "tickets" / TICKET / "tests-evidences" / "planner-facts.md"
    script = SCRIPT.format(log=str(log), facts=str(facts), answers=json.dumps(answers))
    return StandInAiToolAdapter(script=script)


def prompts(root: Path, name: str, agent: str) -> List[str]:
    """Read the prompts the stand-in tool received for one agent, in order."""
    files = sorted(log_folder(root, name).glob(f"{agent}-*.txt"), key=lambda path: int(path.stem.rsplit("-", 1)[1]))
    return [path.read_text(encoding="utf-8") for path in files]


def planning(root: Path, tool: StandInAiToolAdapter) -> Tuple[TicketPlanning, io.StringIO]:
    """Build the flow with a plain console on a string."""
    stream = io.StringIO()
    console = TerminalConsole(ModeProbe(plain=True, stdout=stream))
    return TicketPlanning(root, console=console, adapter=tool), stream


def plan(root: Path, tool: StandInAiToolAdapter) -> str:
    """Run the flow on the sample ticket and return what it printed."""
    flow, stream = planning(root, tool)
    run(flow.plan(TICKET))
    return stream.getvalue()
