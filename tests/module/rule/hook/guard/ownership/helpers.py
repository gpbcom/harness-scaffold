from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import List, NamedTuple

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_task

TICKET = "T9.01"
BLOCK = re.compile(r"```json\n(.*?)\n```", re.DOTALL)


class Layout(NamedTuple):
    """The folders of one test: the main checkout, its worker worktree folder and a folder beside both."""

    checkout: Path
    worktrees: Path
    outside: Path


def a_layout(root: Path) -> Layout:
    """Build the main checkout and the folder of its worktrees, as ``.<checkout>-hscaffold`` beside it."""
    checkout = root / "project"
    worktrees = root / ".project-hscaffold"
    outside = root / "elsewhere"
    for folder in (checkout, worktrees, outside):
        folder.mkdir(parents=True)
    return Layout(checkout, worktrees, outside)


def a_worktree(layout: Layout, task: str, ticket: str = TICKET) -> Path:
    """Create the worktree folder of one task, named ``<ticket>-<task>``."""
    worktree = layout.worktrees / f"{ticket}-{task}"
    worktree.mkdir(parents=True)
    return worktree


def plan_folder(layout: Layout, ticket: str = TICKET) -> Path:
    """Return the folder of the ticket's plan in the main checkout, created."""
    folder = layout.checkout / "docs" / "tickets" / ticket
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def write_plan(layout: Layout, ticket: str = TICKET) -> TicketPlanFile:
    """Write a plan of two waves in the main checkout.

    Wave one is K01, which owns ``src/a.py`` and the folder ``src/pkg``, and K02, which owns ``src/b.py``. Wave two
    is K03, which depends on K01 and owns ``src/c.py``.
    """
    plan = TicketPlanFile(plan_folder(layout, ticket))
    plan.write(
        "A title",
        [
            a_task("K01", agent="test-writer", files=["src/a.py", "src/pkg"]),
            a_task("K02", agent="test-writer", files=["src/b.py"]),
            a_task("K03", agent="implementer", depends_on=["K01"], files=["src/c.py"]),
        ],
    )
    return plan


def write_cyclic_plan(layout: Layout, ticket: str = TICKET) -> None:
    """Write a plan whose json block holds a cycle, which the task graph refuses."""
    plan = write_plan(layout, ticket)
    text = plan.path.read_text(encoding="utf-8")
    match = BLOCK.search(text)
    assert match is not None
    data = json.loads(match.group(1))
    data[0]["depends-on"] = ["K03"]
    plan.path.write_text(
        text.replace(match.group(1), json.dumps(data, indent=2)),
        encoding="utf-8",
        newline="\n",
    )


def event(cwd: Path, paths: List[str]) -> HookEvent:
    """Build the event of the ownership hook."""
    return HookEvent(name=HookName.GUARD_OWNERSHIP, tool="claude-code", cwd=str(cwd), paths=paths, agent_id=None)
