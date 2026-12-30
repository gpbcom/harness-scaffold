from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_task
from tests.module.ticket.run.helpers import git

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
PHASES_FOLDER = Path("docs") / "specs" / "00-vision" / "roadmap" / "phases"
TASK_FILE = "src/t101/sample.py"
WORKER_LOG = "worker.log"
WORKER_SCRIPT = """\
import json
import os
import sys
from pathlib import Path

if sys.argv[1:] == ["--version"]:
    sys.stdout.write("stand-in 1.0.0\\n")
    raise SystemExit(0)
prompt = sys.stdin.read()
with Path(os.environ["WORKER_LOG"]).open("a", encoding="utf-8") as log:
    log.write(prompt + "\\n")
answer = {"status": "done"}
if prompt.startswith("Agent: reviewer"):
    answer = {"verdict": "approve", "findings": []}
if prompt.startswith("Agent: explainer"):
    answer = {"explain": "# Explanation\\n", "implementation": "# Implementation\\n"}
sys.stdout.write(json.dumps({"result": json.dumps(answer), "is_error": False}))
"""


def marker(ticket_id: str) -> str:
    """Name the text that the brief of the task of a ticket holds, to find it in what a worker was sent."""
    return "marker-" + re.sub(r"\W", "", ticket_id).lower()


def write_roadmap(root: Path, tickets: Dict[str, List[str]]) -> None:
    """Write one phase page per phase and the ticket graph, the ticket IDs mapped to their prerequisites."""
    phases: Dict[str, List[str]] = {}
    for ticket_id in sorted(tickets):
        phases.setdefault(ticket_id.split(".")[0][1:], []).append(ticket_id)
    folder = root / PHASES_FOLDER
    (folder / "gantt").mkdir(parents=True, exist_ok=True)
    for phase, ids in phases.items():
        rows = "\n".join(
            f"| {ticket_id} Ticket {ticket_id} | Delivers {ticket_id}. | `src/{ticket_id.lower()}/` | It works. |"
            for ticket_id in ids
        )
        page = (
            f"# \U0001f6e3️ P{phase}: Phase {phase}\n\n"
            "## Epics\n\n"
            "| Epic | Title | Goal | Sprints | Tickets | Done when |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| E{phase}.1 | Epic {phase} | Goal | S1 | {ids[0]} to {ids[-1]} | Done |\n\n"
            '### <a id="s1"></a>S1 Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n"
            f"{rows}\n"
        )
        (folder / f"0{phase}-p{phase}-sample.md").write_text(page, encoding="utf-8")
    graph = {"tickets": {ticket_id: {"deps": deps} for ticket_id, deps in tickets.items()}}
    (folder / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")


def task_file(ticket_id: str) -> str:
    """Name the file that the code task of a ticket owns, apart from every other ticket's, so none holds another."""
    return "src/" + re.sub(r"\W", "", ticket_id).lower() + "/sample.py"


def write_plan(root: Path, ticket_id: str, approved: bool = False) -> Path:
    """Write the plan of two tasks for a ticket, awaiting approval unless told otherwise, and return its path."""
    plan = TicketPlanFile(root / "docs" / "tickets" / ticket_id)
    tests = a_task("K01", agent="test-writer", files=[f"tests/{task_file(ticket_id)}"], brief=marker(ticket_id))
    code = a_task("K02", agent="implementer", depends_on=["K01"], files=[task_file(ticket_id)], brief=marker(ticket_id))
    plan.write("Sample", [tests, code])
    if approved:
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
    return plan.path


def make_stale(plan_path: Path, ticket_id: str) -> None:
    """Change the json block of a plan without rendering its view again, so that its check fails."""
    text = plan_path.read_text(encoding="utf-8")
    assert marker(ticket_id) in text
    plan_path.write_text(text.replace(f'"brief": "{marker(ticket_id)}"', '"brief": "changed"'), encoding="utf-8")


def init_repository(root: Path) -> None:
    """Make the project a git repository on ``develop`` with everything committed."""
    git(root, "init", "-q", "-b", "develop")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    git(root, "config", "commit.gpgsign", "false")
    commit_all(root)


def commit_all(root: Path) -> None:
    """Commit every file of the project on the current branch."""
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "start")


def merge(root: Path, ticket_id: str) -> None:
    """Record the merge of a ticket as an empty commit ``<ID>: merged`` on ``develop``."""
    git(root, "commit", "-q", "--allow-empty", "-m", f"{ticket_id}: merged")


def confirm(arguments: List[str], answer: str) -> Result:
    """Run the command line with ``answer`` typed at its prompt."""
    application = HscaffoldCommand().application()
    return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input=answer + "\n")


def files_outside_git(root: Path) -> Dict[str, bytes]:
    """Read every file of the project but git's own."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }
