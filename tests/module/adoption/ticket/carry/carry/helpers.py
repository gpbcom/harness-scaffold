"""A sample repository worked with the bootstrap harness, one ticket in each state and one already merged."""

from __future__ import annotations

# Standard library imports
import asyncio
import json
import os
import shutil
import subprocess
from datetime import UTC, datetime, timedelta
from itertools import count
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.ticket.carry.carry import TicketCarry
from tests.module.adoption.ticket.carry.stand_in_board import StandInBoard
from tests.module.lifecycle.tty import TtyProbe

MOMENT = datetime(2026, 6, 1, 12, 0, 0, tzinfo=UTC)
BACKUP_ID = "20260601T120000Z"
PERSON = "alice"
NOT_PLANNED = "T1.01"
AWAITING = "T1.02"
APPROVED = "T1.03"
STOPPED = "T1.04"
CODE_REVIEW = "T1.05"
PUSH_APPROVED = "T1.06"
PULL_REQUEST = "T1.07"
MERGED = "T1.08"
OPEN_TICKETS = [NOT_PLANNED, AWAITING, APPROVED, STOPPED, CODE_REVIEW, PUSH_APPROVED, PULL_REQUEST]
CARRIED = [AWAITING, APPROVED, STOPPED, CODE_REVIEW, PUSH_APPROVED]
ALL_TICKETS = [*OPEN_TICKETS, MERGED]
SKIPPED = [NOT_PLANNED, PULL_REQUEST]
STAGES = {
    NOT_PLANNED: "not-planned",
    AWAITING: "awaiting-approval",
    APPROVED: "approved",
    STOPPED: "stopped",
    CODE_REVIEW: "code-review",
    PUSH_APPROVED: "push-approved",
    PULL_REQUEST: "pull-request",
}
PLAN_LINE_APPROVED = "**Plan:** 🟢 Approved"
PLAN_LINE_AWAITING = "**Plan:** 🟡 Awaiting approval"
PUSH_LINE_AWAITING = "**Push:** 🟡 Awaiting code review"
PUSH_LINE_APPROVED = "**Push:** 🟢 Approved"
APPROVAL_ROW = "| 2026-05-30 09:00 | Plan approved by the person | 👤 person | 🟢 Approved |"
PULL_REQUEST_URL = "https://github.com/example/demo/pull/7"
CODE_FILE = "src/app.py"
TASK_IDS = ["K01", "K02", "K03", "K04", "K05"]
INTEGRATED = {STOPPED: TASK_IDS[:3], CODE_REVIEW: TASK_IDS, PUSH_APPROVED: TASK_IDS, PULL_REQUEST: TASK_IDS}
HARNESS_YAML = """project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: false
  board: true
  rules: false
  qa: false
"""


def fixed_clock() -> datetime:
    return MOMENT


def ticking_clock() -> Callable[[], datetime]:
    ticks = count()
    return lambda: MOMENT + timedelta(milliseconds=next(ticks))


def title_of(ticket: str) -> str:
    return f"Sample ticket {ticket}"


def a_task(number: int, depends_on: Sequence[str], agent: str = "implementer", wave: int = 1) -> Dict[str, JsonValue]:
    interface = "part_1.value() -> int" if agent == "test-writer" else ""
    task_id = f"K{number:02d}"
    return {
        "id": task_id,
        "title": f"Task {task_id}",
        "agent": agent,
        "depends_on": list(depends_on),
        "files": [f"src/part_{number}.py"],
        "brief": f"Write part {number}.",
        "done_when": "The tests pass.",
        "wave": wave,
        "interface": interface,
        "changes": [],
    }


def sample_tasks() -> List[Dict[str, JsonValue]]:
    return [
        a_task(1, [], "test-writer"),
        a_task(2, ["K01"], wave=2),
        a_task(3, ["K01"], wave=2),
        a_task(4, ["K01", "K02"], wave=3),
        a_task(5, ["K01", "K03", "K04"], wave=4),
    ]


def put_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def ticket_folder(root: Path, ticket: str) -> Path:
    return root / "docs" / "tickets" / ticket


def state_file(root: Path, ticket: str) -> Path:
    return root / ".git" / "erp" / ticket / "state.json"


def write_plan(
    root: Path, ticket: str, approved: bool, push: Optional[str] = None, tasks: Optional[List[JsonValue]] = None
) -> None:
    lines = [f"# 🎫 {ticket}: {title_of(ticket)}", "", PLAN_LINE_APPROVED if approved else PLAN_LINE_AWAITING, ""]
    if push:
        lines += [push, ""]
    block = json.dumps(tasks if tasks is not None else sample_tasks(), indent=2, ensure_ascii=False)
    lines += ["## 📑 Summary", "", "The plan of a sample ticket.", "", "```json", block, "```", ""]
    put_file(ticket_folder(root, ticket) / "PLAN.md", "\n".join(lines))


def write_progress(root: Path, ticket: str, rows: Sequence[str]) -> None:
    lines = [f"# 🎫 {ticket}: Progress", "", "## 📆 Events", "", "| Time | Event | By | Result |", "|---|---|---|---|"]
    put_file(ticket_folder(root, ticket) / "PROGRESS.md", "\n".join([*lines, *rows, ""]))


def write_state(root: Path, ticket: str, integrated: Sequence[str], paths: Sequence[str]) -> None:
    state = {"ticket": ticket, "integrated": list(integrated), "paths": list(paths), "tree": ""}
    put_file(state_file(root, ticket), json.dumps(state, indent=2) + "\n")
    age(state_file(root, ticket), 3600)


def age(path: Path, seconds: int) -> None:
    stamp = (MOMENT - timedelta(seconds=seconds)).timestamp()
    os.utime(path, (stamp, stamp))


def run_git(root: Path, *arguments: str) -> str:
    environment = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    identity = ["-c", "user.name=Sample", "-c", "user.email=sample@example.com"]
    return subprocess.run(
        ["git", *identity, *arguments], cwd=root, env=environment, check=True, capture_output=True, encoding="utf-8"
    ).stdout


def merge_on_develop(root: Path, ticket: str) -> None:
    run_git(root, "add", f"docs/tickets/{ticket}")
    run_git(root, "commit", "--quiet", "-m", f"{ticket}: {title_of(ticket)}")
    run_git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")


def forget_develop(root: Path) -> None:
    run_git(root, "update-ref", "-d", "refs/remotes/origin/develop")


def a_repository(root: Path) -> Path:
    put_file(root / ".claude" / "scripts" / "bootstrap_harness" / "__init__.py", "")
    put_file(root / CODE_FILE, "VALUE = 1\n")
    put_file(root / "README.md", "# Demo\n")
    (root / ".git").mkdir()
    if shutil.which("git"):
        run_git(root, "init", "--quiet")
        run_git(root, "add", "src", "README.md")
        run_git(root, "commit", "--quiet", "-m", "Start")
        run_git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
    put_file(root / CODE_FILE, "VALUE = 2\n")
    for ticket in ALL_TICKETS:
        put_file(ticket_folder(root, ticket) / "TICKET.md", f"# 🎫 {ticket}: {title_of(ticket)}\n")
        rows = [] if ticket in (NOT_PLANNED, AWAITING) else [APPROVAL_ROW]
        if ticket == PULL_REQUEST:
            rows.append(f"| 2026-05-31 10:00 | Pull request opened: {PULL_REQUEST_URL} | ticket-run | 🟢 |")
        write_progress(root, ticket, rows)
    write_plan(root, AWAITING, approved=False)
    write_plan(root, APPROVED, approved=True)
    write_plan(root, STOPPED, approved=True)
    write_plan(root, CODE_REVIEW, approved=True, push=PUSH_LINE_AWAITING)
    write_plan(root, PUSH_APPROVED, approved=True, push=PUSH_LINE_APPROVED)
    write_plan(root, PULL_REQUEST, approved=True, push=PUSH_LINE_APPROVED)
    write_state(root, APPROVED, [], [f"docs/tickets/{APPROVED}/"])
    for ticket, integrated in INTEGRATED.items():
        owned = [CODE_FILE] if ticket == CODE_REVIEW else [f"src/part_{ticket}.py"]
        write_state(root, ticket, integrated, [*owned, f"docs/tickets/{ticket}/"])
    write_plan(root, MERGED, approved=True, push=PUSH_LINE_APPROVED)
    write_state(root, MERGED, TASK_IDS, [f"src/part_{MERGED}.py", f"docs/tickets/{MERGED}/"])
    if shutil.which("git"):
        merge_on_develop(root, MERGED)
    return root


def snapshot(root: Path, skipped: Tuple[str, ...] = ()) -> Dict[str, Tuple[bytes, int]]:
    found: Dict[str, Tuple[bytes, int]] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_file() and not relative.startswith(skipped):
            found[relative] = (path.read_bytes(), path.stat().st_mtime_ns)
    return found


def contents(root: Path, skipped: Tuple[str, ...] = ()) -> Dict[str, bytes]:
    return {name: content for name, (content, _) in snapshot(root, skipped).items()}


def a_carry(
    root: Path,
    options: Optional[AdoptOptions] = None,
    answers: str = "",
    interactive: bool = False,
    board: Optional[StandInBoard] = None,
    clock: Optional[Callable[[], datetime]] = None,
) -> Tuple[TicketCarry, TtyProbe]:
    probe = TtyProbe(answers=answers, interactive=interactive)
    carry = TicketCarry(
        root,
        options if options else AdoptOptions(assume_yes=True),
        console=TerminalConsole(probe=probe),
        board=board,
        clock=clock if clock else fixed_clock,
        person=PERSON,
    )
    return carry, probe


def run(carry: TicketCarry) -> None:
    asyncio.run(carry.execute())


def said(probe: TtyProbe) -> str:
    return " ".join(probe.output.getvalue().split())
