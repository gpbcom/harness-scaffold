from __future__ import annotations

import io
import json
import shutil
import subprocess
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter

ConsoleFactory = Callable[..., Tuple[TerminalConsole, io.StringIO]]
TaskFactory = Callable[..., PlanTask]
PlanWriter = Callable[..., TicketPlanFile]
ToolFactory = Callable[..., StandInAiToolAdapter]
Planner = Callable[..., str]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Write the smallest project with one ticket to open, T1.01, after T1.00, and one specification item."""
    root = tmp_path / "project"
    harness = (
        "project:\n  name: demo\nlanguages: [python]\ngit:\n  host: github\nproject-management:\n  tool: none\n"
        "ai-tools:\n  - {id: claude-code, scope: project}\nmodules:\n  tickets: true\n  specs: true\n"
    )
    phase = (
        '# P1: Sample\n\n### <a id="s01"></a>S01: Sample\n\n'
        "| Ticket | Delivers | Where | Done when |\n| --- | --- | --- | --- |\n"
        "| T1.00 Base ticket | A base. | `src/base/` | The base works. |\n"
        "| T1.01 Sample ticket | A sample, as UC-F5-01 says. | `src/sample/` | The sample works. |\n"
    )
    graph = {"tickets": {"T1.00": {"deps": [], "sprint": "S01"}, "T1.01": {"deps": ["T1.00"], "sprint": "S01"}}}
    pages = {
        "harness.yaml": harness,
        "docs/specs/00-vision/roadmap/phases/01-p1-sample.md": phase,
        "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json": json.dumps(graph),
        "docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-sample.md": "# UC-F5-01 Sample\n\nA sample.\n",
    }
    for name, text in pages.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


@pytest.fixture
def repository(project: Path) -> Path:
    """Make the sample project a Git repository on ``develop`` with one commit."""
    if shutil.which("git") is None:
        pytest.skip("git is not on the PATH of this machine.")
    identity = ["-c", "user.name=Tester", "-c", "user.email=tester@example.com", "-c", "commit.gpgsign=false"]
    for arguments in (["init", "-b", "develop"], ["add", "-A"], [*identity, "commit", "-m", "Initial commit"]):
        subprocess.run(["git", *arguments], cwd=project, check=True, capture_output=True)
    return project


@pytest.fixture
def console_of() -> ConsoleFactory:
    """Build a plain console that no agent variable reaches, which reads ``answers`` and prints to a string."""

    def build(answers: str = "", environment: Optional[Dict[str, str]] = None) -> Tuple[TerminalConsole, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(environment=environment or {}, plain=True, stdin=io.StringIO(answers), stdout=stream)
        return TerminalConsole(probe), stream

    return build


@pytest.fixture
def task_of() -> TaskFactory:
    """Build a valid plan task, a doc writer's owning one file named after its ID unless told otherwise."""

    def build(
        task_id: str,
        agent: str = "doc-writer",
        depends_on: Optional[List[str]] = None,
        files: Optional[List[str]] = None,
        brief: str = "Do the work.",
        interface: str = "",
    ) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=f"Task {task_id}",
            agent=agent,
            depends_on=depends_on or [],
            files=files or [f"src/{task_id.lower()}.py"],
            brief=brief,
            done_when="It is done.",
            interface=interface,
        )

    return build


@pytest.fixture
def plan_of(project: Path) -> PlanWriter:
    """Write the plan of a ticket of the sample project, awaiting approval."""

    def write(tasks: List[PlanTask], ticket_id: str = "T1.01") -> TicketPlanFile:
        plan = TicketPlanFile(project / "docs" / "tickets" / ticket_id)
        plan.write("Sample ticket", tasks)
        return plan

    return write


@pytest.fixture
def tool_of(tmp_path: Path) -> ToolFactory:
    """Build a stand-in AI tool that answers the ticket writer and the planner, and records each call.

    The planner's answers are given in turn, the last one repeated. Each call is recorded in ``tmp_path/calls`` as
    ``<agent>-<number>.txt``, which holds ``True`` when the planner's facts file existed at the call.
    """

    def build(plans: Optional[List[List[PlanTask]]] = None, assumptions: bool = False) -> StandInAiToolAdapter:
        three = [
            {
                "id": "K01",
                "agent": "test-writer",
                "depends-on": [],
                "files": ["tests/test_sample.py"],
                "interface": "sample.Sample",
            },
            {
                "id": "K02",
                "agent": "implementer",
                "depends-on": ["K01"],
                "files": ["src/sample.py"],
                "interface": "sample.Sample",
            },
            {"id": "K03", "agent": "doc-writer", "depends-on": ["K02"], "files": ["README.md"]},
        ]
        common: Dict[str, JsonValue] = {"brief": "Do the work.", "done-when": "It is done.", "interface": ""}
        default = [{**common, **task, "title": f"Task {task['id']}", "covers": []} for task in three]
        answers = [[task.model_dump(mode="json", by_alias=True) for task in tasks] for tasks in plans or []]
        planner_assumed = ["The sample is written in Python."] if assumptions else []
        writer = {
            "delivers": "A sample.",
            "criteria": ["The sample works."],
            "sections": "",
            "out-of-scope": "Nothing else.",
            "assumptions": ["The sample has no screen."] if assumptions else [],
        }
        replies = {
            "ticket-writer": [json.dumps(writer)],
            "planner": [json.dumps({"tasks": tasks, "assumptions": planner_assumed}) for tasks in answers or [default]],
        }
        calls = tmp_path / "calls"
        calls.mkdir(exist_ok=True)
        facts = tmp_path / "project" / "docs" / "tickets" / "T1.01" / "tests-evidences" / "planner-facts.md"
        script = (
            "import sys\nfrom pathlib import Path\n"
            "agent = sys.stdin.read().splitlines()[0].replace('Agent:', '').strip()\n"
            f"calls = Path({str(calls)!r})\n"
            "number = len(list(calls.glob(agent + '-*.txt')))\n"
            f"(calls / f'{{agent}}-{{number}}.txt').write_text(str(Path({str(facts)!r}).exists()), encoding='utf-8')\n"
            f"answers = {replies!r}[agent]\n"
            "print(answers[min(number, len(answers) - 1)])\n"
        )
        return StandInAiToolAdapter(script=script)

    return build


@pytest.fixture
def plan_ticket(project: Path, console_of: ConsoleFactory, tool_of: ToolFactory) -> Planner:
    """Run the planning flow on T1.01 of the sample project with a stand-in tool, and return what it printed."""

    def run_planning(tool: Optional[StandInAiToolAdapter] = None) -> str:
        console, stream = console_of()
        run(TicketPlanning(project, console=console, adapter=tool or tool_of()).plan("T1.01"))
        return stream.getvalue()

    return run_planning
